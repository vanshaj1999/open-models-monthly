param([Parameter(Mandatory = $true)][string]$Cmd, [string]$A1 = "", [string]$A2 = "", [string]$A3 = "", [string]$A4 = "",
      [Parameter(ValueFromRemainingArguments = $true)]$Rest)
$ErrorActionPreference = "Stop"
$Root = if ($env:REMOTE_ROOT) { $env:REMOTE_ROOT.TrimEnd("\") } else { "C:\month-tests" }
$Bin = "$Root\llamacpp"
$Models = "$Root\models"
$PidFile = "$Root\server.pid"
$TempLog = "$Root\gpu.csv"
$Busy = @("Adobe Premiere Pro", "AfterFX", "Adobe Media Encoder", "Resolve", "Photoshop", "Unity",
    "UnrealEditor", "blender", "obs64")
$Build = "b12973"
$Rel = "https://github.com/ggml-org/llama.cpp/releases/download/$Build"
$HotC = 83
$StartMaxC = 70

function Get-Gpu {
    $q = (& nvidia-smi --query-gpu=temperature.gpu,memory.used,memory.free,power.draw,utilization.gpu `
        --format=csv,noheader,nounits).Trim() -split ",\s*"
    [pscustomobject]@{ temp = [int]$q[0]; used = [int]$q[1]; free = [int]$q[2]; watts = [double]$q[3]; util = [int]$q[4] }
}

function Get-State {
    $reasons = @()
    $apps = Get-Process -Name $Busy -ErrorAction SilentlyContinue
    if ($apps) { $reasons += "edit app: " + (($apps | Select-Object -ExpandProperty Name -Unique) -join ",") }
    $gpu = Get-Gpu
    $ours = Test-Path $PidFile
    if (-not $ours -and $gpu.free -lt 20000) { $reasons += "vram free $($gpu.free) MB" }
    if ($gpu.temp -ge $HotC) { $reasons += "gpu hot $($gpu.temp)C" }
    [pscustomobject]@{ ok = ($reasons.Count -eq 0); reasons = $reasons; vram_free_mb = $gpu.free; temp_c = $gpu.temp; server = $ours }
}

function Stop-Server {
    if (Test-Path $PidFile) {
        $id = [int](Get-Content $PidFile)
        Stop-Process -Id $id -Force -ErrorAction SilentlyContinue
        Remove-Item $PidFile -Force
    }
}

switch ($Cmd) {
    "precheck" {
        $s = Get-State
        if (-not $s.server -and $s.temp_c -ge $StartMaxC) { $s.ok = $false; $s.reasons += "cooling $($s.temp_c)C" }
        $s | ConvertTo-Json -Compress
    }
    "gpu" { Get-Gpu | ConvertTo-Json -Compress }
    "install" {
        New-Item -ItemType Directory -Force -Path $Bin, $Models | Out-Null
        foreach ($z in @("llama-$Build-bin-win-cuda-13.5-x64.zip", "cudart-llama-bin-win-cuda-13.5-x64.zip")) {
            & curl.exe -sSL -o "$Root\$z" "$Rel/$z"
            Expand-Archive -Force -Path "$Root\$z" -DestinationPath $Bin
            Remove-Item "$Root\$z"
        }
        cmd /c "`"$Bin\llama-server.exe`" --version 2>&1"
    }
    "clear-models" {
        Stop-Server
        Get-ChildItem $Models -Filter *.gguf -ErrorAction SilentlyContinue | Remove-Item -Force
        "cleared"
    }
    "fetch" {
        # A1 = repo, A2 = file path in the repo, A3 = sha256. Keeps the file name so split parts load together.
        $dest = "$Models\" + (Split-Path $A2 -Leaf)
        if (-not (Test-Path $dest)) { & curl.exe -sSL -o $dest "https://huggingface.co/$A1/resolve/main/$A2" }
        $h = (Get-FileHash -Algorithm SHA256 $dest).Hash.ToLower()
        if ($A3 -and $h -ne $A3.ToLower()) { Remove-Item $dest; throw "hash mismatch for $A2 ($h)" }
        "ok $A2 $h"
    }
    "start" {
        # A1 = model file name, A2 = context size, A3 = extra llama-server arguments.
        Stop-Server
        $ctx = if ($A2) { $A2 } else { "32768" }
        # PowerShell -File binds a value that starts with "-" as a parameter name, so it lands in $Rest.
        if (-not $A3 -and $Rest) { $A3 = $Rest -join " " }
        $line = "`"$Bin\llama-server.exe`" -m `"$Models\$A1`" --jinja -ngl 99 -c $ctx -np 1 -t 8 " +
                "--host 127.0.0.1 --port 8090 --no-webui --log-file `"$Root\server.log`" $A3"
        $r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $line }
        if ($r.ReturnValue -ne 0) { throw "server start failed: $($r.ReturnValue)" }
        $r.ProcessId | Set-Content $PidFile
        $wd = "powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File " +
              "`"$Root\gpu-server.ps1`" watchdog $($r.ProcessId) `"$A1`""
        Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $wd } | Out-Null
        "started $($r.ProcessId)"
    }
    "watchdog" {
        # Logs GPU heat and memory every 15 s, and stops the server when the GPU is too hot or the PC is needed.
        $id = [int]$A1
        $deadline = (Get-Date).AddHours(8)
        if (-not (Test-Path $TempLog)) { Add-Content $TempLog "time,model,temp_c,used_mb,watts,util" }
        while ((Get-Process -Id $id -ErrorAction SilentlyContinue) -and (Get-Date) -lt $deadline) {
            Start-Sleep -Seconds 15
            $g = Get-Gpu
            Add-Content $TempLog "$(Get-Date -Format s),$A2,$($g.temp),$($g.used),$($g.watts),$($g.util)"
            $s = Get-State
            if (-not $s.ok) {
                Add-Content "$Root\watchdog.log" "$(Get-Date -Format s) stop $id : $($s.reasons -join '; ')"
                break
            }
        }
        Stop-Process -Id $id -Force -ErrorAction SilentlyContinue
        if ((Test-Path $PidFile) -and ((Get-Content $PidFile) -eq "$id")) { Remove-Item $PidFile -Force }
    }
    "stop" { Stop-Server; "stopped" }
    "cleanup" {
        Stop-Server
        Start-Sleep -Seconds 2
        Remove-Item -Recurse -Force $Root
        "removed $Root"
    }
    default { throw "unknown command $Cmd" }
}
