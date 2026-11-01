# Overnight model test report

Generated 2026-10-28 10:08:07. Baselines are the models already in llama-swap; `*` marks the new candidates.

| model | status | quality | tok/s | prefill | ctx | VRAM MiB | load s | vision |
|---|---|---|---|---|---|---|---|---|
| qwen3-coder-30b | ok | 10/10 | 162.0 | 156.0 | 99328 | 23140 | 11 | - |
| eco | ok | 10/10 | 129.4 | 104.2 | 99328 | 23140 | 11 | - |
| dumb | ok | 10/10 | 129.2 | 249.1 | 2048 | 2974 | 10 | - |
| raon-mini | ok | 10/10 | 89.4 | 76.4 | 65536 | 19414 | 11 | - |
| heretic | ok | 10/10 | 73.4 | 28.1 | 100608 | 20932 | 14 | - |
| *swift15-heretic | ok | 10/10 | 73.2 | 75.7 | 176128 | 20594 | 13 | pass |
| *qwen38-27b-gsq-iq3xxs | ok | 10/10 | 70.5 | 85.1 | 213504 | 20856 | 14 | pass |
| gsq-rco | ok | 10/10 | 66.7 | 28.0 | 202752 | 21142 | 21 | - |
| turbo | ok | 10/10 | 59.2 | 27.5 | 65536 | 23262 | 13 | - |
| ocr-vlm | ok | 10/10 | 42.9 | 29.0 | 225024 | 22996 | 13 | pass |
| huihui | ok | 10/10 | 39.0 | 28.4 | 180480 | 22982 | 14 | - |
| swift | ok | 10/10 | 38.7 | 28.4 | 171008 | 22994 | 14 | - |
| *nanbeige43-33b | ok | 10/10 | 36.9 | 36.3 | 37120 | 23038 | 18 | - |
| q38-27b-q5 | ok | 10/10 | 34.2 | 28.5 | 100864 | 22974 | 16 | - |
| planner | ok | 10/10 | 34.1 | 28.2 | 100864 | 22970 | 24 | - |
| *flash-next-abl-iq2xs | ok | 10/10 | 33.6 | 24.4 | 16384 | 22974 | 27 | pass |
| *flash-next-gsq-iq2xs | ok | 10/10 | 32.9 | 26.2 | 16384 | 23036 | 26 | pass |
| *ornith-122b-q3km | ok | 10/10 | 29.3 | 21.1 | 16384 | 22854 | 58 | - |
| q35-122b | ok | 10/10 | 25.3 | 14.5 | 32768 | 22882 | 49 | - |
| flash-next-q4 | ok | 10/10 | 23.3 | 19.2 | 32768 | 22730 | 72 | - |
| flash-next-q5 | ok | 10/10 | 13.3 | 7.9 | 32768 | 22950 | 120 | - |
| flash-next-q6 | ok | 10/10 | 11.1 | 9.2 | 32768 | 22768 | 130 | - |
| *deepseek-v41-flash-iq1m | ok | 4/4 | 2.1 | 2.1 | 16384 | 22784 | 197 | pass |
| *unlimited-ocr2-q8 | ok | ocr pass | - | - | - | - | - | - |
| *sage-a15 | ok | 5/10 | 144.4 | 68.3 | 205824 | 23080 | 6 | - |

## Failures and notes

## Per-prompt detail

- **qwen3-coder-30b**: 
- **eco**: 
- **dumb**: 
- **raon-mini**: 
- **heretic**: 
- **swift15-heretic**: 
- **qwen38-27b-gsq-iq3xxs**: 
- **gsq-rco**: 
- **turbo**: 
- **ocr-vlm**: 
- **huihui**: 
- **swift**: 
- **nanbeige43-33b**: 
- **q38-27b-q5**: 
- **planner**: 
- **flash-next-abl-iq2xs**: 
- **flash-next-gsq-iq2xs**: 
- **ornith-122b-q3km**: 
- **q35-122b**: 
- **flash-next-q4**: 
- **flash-next-q5**: 
- **flash-next-q6**: 
- **deepseek-v41-flash-iq1m**: 
- **sage-a15**: code_prime=fail: ; code_fib=fail: ; reason_bat=fail: ; sk_lang=fail: ; sk_math=fail: 

## Hard round (9 harder prompts: LRU cache, interval merge, travel-time math, letter counting, ordering logic, Slovak grammar and translation, 4k-token recall, exact formatting)

| model | hard score | failed prompts |
|---|---|---|
| swift15-heretic | 9/9 | - |
| qwen38-27b-gsq-iq3xxs | 9/9 | - |
| nanbeige43-33b | 9/9 | - |
| flash-next-gsq-iq2xs | 9/9 | - |
| flash-next-abl-iq2xs | 9/9 | - |
| eco | 9/9 | - |
| flash-next-q4 | 9/9 | - |
| flash-next-q5 | 9/9 | - |
| heretic | 9/9 | - |
| huihui | 9/9 | - |
| ocr-vlm | 9/9 | - |
| planner | 9/9 | - |
| q35-122b | 9/9 | - |
| q38-27b-q5 | 9/9 | - |
| qwen3-coder-30b | 9/9 | - |
| swift | 9/9 | - |
| turbo | 9/9 | - |
| ornith-122b-q3km | 9/9 | - |
| raon-mini | 9/9 | - |
| flash-next-q6 | 8/9 | list_exact |
| gsq-rco | 8/9 | sk_grammar |
| dumb | 7/9 | count_r, recall_4k |
| deepseek-v41-flash-iq1m | 5/9 | sk_grammar, sk_translate, recall_4k, list_exact |
| sage-a15 | 1/9 | code_lru, code_intervals, math_train, count_r, logic_order, sk_grammar, sk_translate, list_exact |

## Notes

- Sage-A1.5 thinks for thousands of tokens per answer; at temperature 0.2 it loops instead of finishing. Direct tests at 0.6 pass, so judge it at its recommended sampling.
- Flash-Next and DeepSeek ran with a pinned 16384 context; their real ceiling is higher.
- Unlimited-OCR-2 was tested through Transformers (not llama-swap): reads all lines of a generated invoice with bounding boxes.
- Qwen-Image-2.1 and MOSS-Image-SFT each produced a correct test image (fox with a HELLO sign), in about 80 s and 50 s.
- Flint cannot run on a 24 GB GPU (needs 141 GB+).
- The first-round test (10 prompts) tied almost every model at 10/10, so it separates nothing; the hard round helps only a little.
