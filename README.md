# New open models, tested on one GPU

Maker benchmarks are hard to compare, so I run each month's open-weight releases through one fixed test on one consumer GPU: a 300-question exam, then a coding-agent test on ten small Python bugs. This repo holds the harness, the tasks and the raw November 2026 results.

Article: [The Same AI Model Fixed 2 Bugs, Then All 10. Only My Setup Changed.](https://medium.com/@vanshaj.kakkar/the-same-ai-model-fixed-2-bugs-then-all-10-only-my-setup-changed-2992ac5ffba1) (also on [dev.to](https://dev.to/vanshaj1999/the-same-ai-model-fixed-2-bugs-then-all-10-only-my-setup-changed-54mm))

## What it measures and why

The exam covers what I use a local model for: 100 GSM8K maths, 100 IFEval instruction prompts, 60 BFCL function-calling tasks, 20 multi-turn chats and 20 tool-result conversations. Temperature is 0, seed 23 and thinking is off. A script grades every answer.

The coding test matters most. Each task is a small Python project with a bug report written as a user would: symptoms only, no file names. OpenCode drives the model through `llama-server` until it stops or times out, then hidden tests decide if the fix is real. Five easy bugs get 10 minutes, five hard ones 15.

All runs used one 32 GB consumer GPU, llama.cpp b12973 and a 32K context.

## November 2026 results (clean run)

| Model | Exam /300 | Tools /80 | tok/s | Easy /5 | Hard /5 | Median fix |
|---|---|---|---|---|---|---|
| inkling-2-mini | 275 | 75 | 143 | 5 | 5 | 46 s |
| qwen4-35b-a3b | 269 | 71 | 106 | 5 | 5 | 35 s |
| daisyrose-27b | 277 | 77 | 82 | 5 | 5 | 88 s |
| qwen3.8-27b (August yardstick) | 277 | 78 | 83 | 5 | 4 | 81 s |
| bonsai-2.5-27b (Q2_0) | 270 | 76 | 131 | 5 | 4 | 66 s |
| minicpm5-15b-a2.5b | 256 | 55 | 334 | 5 | 4 | 30 s |
| raon-1-mini | does not load in stock llama.cpp | | | | | |
| sensenova-loop-9b | does not load in stock llama.cpp | | | | | |

Qwen 4 ran with `--n-cpu-moe 12` because its 35.2 GB file does not fit in 32 GB of GPU memory. The three 9/10 models all missed the same hard bug (settings that leak between loads).

## Two runs, and why

`results/coding/` is the first run. Its task folders sat inside a larger git repository, so `git status` and `git diff` returned that repository's unrelated changes, and OpenCode could load Claude Code instruction files from parent folders. Inkling 2 Mini, which runs git often, fixed 2 of 10 there.

`results/coding-clean/` is the rerun the article uses: every task in its own folder outside any repository, with its own `git init` and first commit, and OpenCode started with `OPENCODE_DISABLE_CLAUDE_CODE=1` and `OPENCODE_DISABLE_CLAUDE_CODE_SKILLS=1`. Inkling fixed 10 of 10. Both changes were made at once, so the two effects are not separated. Paths and session ids in the logs are redacted.

## How to run it

You need a GPU machine reachable over SSH, llama.cpp, `uv`, OpenCode and Python 3.11+. Set `GPU_HOST`, and `REMOTE_ROOT` if you do not want `C:\month-tests`. Edit `data/plan.json`, then run `uv run remote/driver.py`. It waits for a free, cool GPU, downloads and checks each model, starts `llama-server`, opens an SSH tunnel, runs both tests, and stops the server between models. The remote script checks free VRAM, logs GPU temperature every 15 seconds, stops at 83 C and starts only below 70 C.

For the coding test, set `CODING_SET=coding-clean` and `CODING_WORK` to a folder outside any git repository. Grade the exam with `uv run harness/grade.py --ref qwen3.8-27b`. `verify.sh` and `verify_hard.sh` check the tasks: visible tests pass on the buggy code, hidden tests fail, and the reference patch makes both pass.

## How a coding task is graded

`run_agent.py` copies `repo/` to a work folder, makes it its own git repository, records the tests, and runs OpenCode with the issue. Afterwards it restores the original tests, adds the hidden test and runs pytest on both suites. A task counts only if both pass and the agent stopped in time.

## Limits

One run per task and ten tasks per model, so a one-bug difference is noise: Qwen3.8 fixed the hardest bug in one run and missed it in the other. Treat this as a filter, not a ranking. The bugs are Python and synthetic. Everything ran in llama.cpp with one 4-bit file per model, so another engine or quant could move a score. No cloud models were tested.

## Data credits

GSM8K is by OpenAI, MIT licensed. IFEval is by Google, Apache-2.0; the checker code in `harness/instruction_following_eval` keeps its licence header. BFCL is by Berkeley Gorilla, Apache-2.0. Task code and results are MIT; see `LICENSE`.
