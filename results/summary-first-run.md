# November open models on one 32 GB GPU: results (4 Dec 2026)

| Model | File GB | Loads in llama.cpp b12973 | Exam /300 | Tools (bfcl+toolresult) /80 | Maths /100 | Instructions /100 | tok/s | Easy fixes /5 | Hard fixes /5 | Median fix time | Peak VRAM GB | Max GPU C |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen3.8-27b | 16.6 | yes | 277 | 78 | 96 | 84 | 83 | 5 | 5 | 126s | 18.5 | 69 |
| qwen4-35b-a3b | 35.2 | yes | 269 | 71 | 99 | 80 | 106 | 5 | 4 | 46s | 18.9 | 45 |
| daisyrose-27b | 16.6 | yes | 277 | 77 | 97 | 84 | 82 | 5 | 4 | 128s | 18.5 | 70 |
| bonsai-2.5-27b | 7.7 | yes | 270 | 76 | 96 | 80 | 131 | 4 | 4 | 92s | 11.0 | 67 |
| minicpm5-15b-a2.5b | 9.8 | yes | 256 | 55 | 97 | 85 | 334 | 5 | 3 | 59s | 11.7 | 61 |
| inkling-2-mini | 16.6 | yes | 275 | 75 | 97 | 84 | 143 | 1 | 1 (+1 late) | 893s | 18.3 | 58 |
| raon-1-mini | 19.7 | no (needs maker fork or unmerged PR) | | | | | | | | | | |
| sensenova-loop-9b | 5.8 | no (needs maker fork or unmerged PR) | | | | | | | | | | |
