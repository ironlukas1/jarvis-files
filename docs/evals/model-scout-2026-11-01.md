# Model scout 2026-11-01

Research only. Nothing downloaded, nothing run on p620, no row added to `bin/model`. Source data: Hugging Face model API (`/api/models/<id>?blobs=true`) read on 2026-11-01, and llama.cpp `src/llama-arch.cpp` and `tools/mtmd/clip-impl.h` on master, to check architectures and projectors.

Sizes are GiB from the HF file listing, "best fit" means the largest quant that leaves room for a 24 GB 3090 with context. Downloads are HF counts on the day. Speeds are NOT measured: every tok/s below is unknown until `bin/bench-model` runs. Per model-rules.md, no row goes in without that.

## What the installed set already covers

- Qwen3.8 27B MTP uncensored tunes: four installed (hauhau Q4_K_P, cyjin IQ4_XS, swift heretic IQ3_S, GSQ-RCO IQ3_XXS). A fifth 27B of the same kind adds little unless it beats them on quality.
- 35B-A3B cyber: Cyber-Tiel IQ4_XS MTP (173 tok/s) is the fastest in the box.
- Small dense: Spark 4B, Gemma E4B, Flint 40B-A2.5B, Raon, Qwen3 Coder 30B.
- Real gaps: (a) small-active MoE that is fast, (b) a 9B-class MTP uncensored model, (c) light OCR, (d) classifiers for routing or flagging. Most of the top 10 target those.

## Top 10, ranked

| # | Repo | Params (active) | Best fit, 24 GB | MTP | mmproj | Downloads | License / gated | Why it is here, vs installed |
|---|---|---|---|---|---|---|---|---|
| 1 | JonathanColetti/Qwen3.8-27B-Uncensored-GGUF | 27B dense | Q5_K_M MTP 18.1 GiB (Q4_K_M MTP 15.6 for context) | yes (MTP files; noMTP twin also published) | yes | 2,569,357 | Apache-2.0 / open | Tagged uncensored, MTP, vision. Same class as hauhau Q4_K_P (16.7 GiB) and cyjin. Most-downloaded uncensored MTP 27B in the set. Head-to-head against hauhau; lighter Q4 option. |
| 2 | llmfan46/gemma-4-26B-A4B-it-uncensored-heretic-GGUF | 26B MoE (about 4B active, from the name; check on load) | Q5_K_M 17.8 GiB (Q6_K 21.0 is tight) | no | yes | 35,529 | Apache-2.0 / open | Only uncensored small-active MoE on the list. gemma4 arch is in llama.cpp. Should be far faster than any installed 27B dense; the bench decides. Different family from Qwen. |
| 3 | llmfan46/Qwen3.8-27B-Uncensored-Heretic-Native-MTP-Preserved-GGUF | 27B dense | Q5_K_M MTP 18.7 GiB (Q4_K_M 16.3) | yes | yes | 24,077 | Apache-2.0 / open | Card says the MTP head is kept intact through the heretic step. Abliteration often strips it, so that's a real difference from the other MTP tunes. Q4_K_M is the safe default. |
| 4 | llmfan46/Qwen3.6-35B-A3B-uncensored-heretic-Native-MTP-Preserved-GGUF | 35B MoE (3B active) | Q4_K_M 20.2 GiB at the ceiling; Q3_K_M 16.0 GiB comfortable | yes | yes | 108,909 | Apache-2.0 / open | Uncensored general 35B-A3B with MTP. Same arch as Cyber-Tiel (qwen35moe) but Qwen3.6 base and not cyber-tuned. Only a bench can say if it beats Cyber-Tiel for general work. |
| 5 | mradermacher/CyberStag-Security-26B-A4B-V1-Uncensored-Heretic-GGUF | 26B MoE (about 4B active) | Q5_K_M 17.8 GiB (Q4_K_M 15.6) | no | no | 2,836 | Apache-2.0 / open | Cyber plus heretic, MoE with few active params. The cyber MoE complement to Cyber-Tiel (35B-A3B). Low download count, so judge on the bench, not the name. No vision. |
| 6 | DavidAU/Qwen3.5-9B-The-Defiant-Fable-Uncensored-Heretic-NEO-IMATRIX-MAX-MTP-GGUF | 9B dense | Q5_K_M MTP 7.3 GiB | yes (MTP files) | yes (3 projector files) | 1,951,204 | Apache-2.0 / open | 9B uncensored with MTP, very cheap to run. Fills the gap between the 4B row (Spark) and the 27B rows. Biggest download count of the small candidates. |
| 7 | mradermacher/Cyber-Ornith-1.5-9B-OBLITERATED-i1-GGUF | 9B dense (qwen3_5) | Q6_K 6.8 GiB (Q4_K_M 5.2) | no | no | 940,943 | Apache-2.0 / open | Cyber plus abliterated research-agent model at 9B. Nothing installed in the 4B to 9B band is cyber-tuned except Spark (4B). Likely fast; measure. |
| 8 | DavidAU/LFM2.5-24B-A2B-Turbo-Brilliance-50X-NEO-MAX-Imatrix-GGUF | 24B MoE (2B active) | Q6_K 18.6 GiB (Q8_0 23.9 is too tight) | no | no | 414,009 | "other" tag (likely the LFM Open License; read the terms) / open | The fastest-active model on the list. lfm2moe is in llama.cpp. Not uncensored by name (Turbo-Brilliance is a reasoning tune), so `for` would be fast general or routing work. |
| 9 | DavidAU/Qwen3.8-27B-Turbo-Brilliance-50X-Reasoning-Instruct-NEO-MAX-MTP-GGUF | 27B dense | Q5_K_M MTP 19.7 GiB (Q4_K_M 17.2 for context) | yes (filenames; `mtp` tag absent) | yes (3) | 687,960 | Apache-2.0 / open | User wishlist item. MTP plus vision, but not uncensored by name. A reasoning-instruct generalist, so it fills a different slot from the uncensored 27B rows. |
| 10 | PaddlePaddle/PaddleOCR-VL-1.6-GGUF | about 0.9B (size-inferred) | single GGUF 0.87 GiB + mmproj 0.82 GiB | no | yes | 99,398 | Apache-2.0 / open | Dedicated OCR VLM. Projector `paddleocr` is in llama.cpp. Installed OCR is ocr-vlm (Qwen3.8 27B vision, 14.2 GiB, 43 tok/s). A 1 GiB OCR model is the cheap bulk-OCR option. |

## Small picks (4B class, classifiers, laptop, OCR alternatives)

| Repo | Role | Size | MTP / mmproj | Downloads | License | Note |
|---|---|---|---|---|---|---|
| mradermacher/CyberSecQwen-4B-GGUF | 4B research agent, cyber | Q4_K_M 2.3 GiB (Q8_0 3.9) | no / no | 8,938 | Apache-2.0 | Cyber-tuned 4B next to Spark 4B. Base is lablab-ai CyberSecQwen-4B. |
| yachen4ever/Qwen3.8-4B-Distill-Heretic-Abliterated-GGUF | 4B uncensored, MTP | Q4_K_M 2.5 GiB | yes / yes | 13,672 | Apache-2.0 | Tagged MTP and qwen3_5. Cheap test of MTP on a 4B. Only one quant published. |
| ibm-granite/granite-guardian-4.1-8b-GGUF | classifier (harm and risk flagging) | Q4_K_M 4.7 GiB (Q3_K_M 3.8) | no / no | 3,361 | Apache-2.0 | Best guard-style classifier here. Granite arch is supported. An 8B is slow for per-message routing, so keep it for flagging. |
| mradermacher/Prompt-Injection-classifier-simple-Qwen-3-0.6b-GGUF | classifier (prompt injection) | IQ4_XS 0.4 GiB | no / no | 234 | Apache-2.0 | Tiny and cheap. Few downloads, quality not verified. Test before use. |
| LiquidAI/LFM3-VL-2B-GGUF | laptop vision | Q4_K_M 1.0 GiB + mmproj Q8 0.18 GiB | no / yes | 48,832 | "other" tag (likely LFM Open License) | lfm3vl projector in llama.cpp. Candidate to beat gemma-4-E2B for `local image`. |
| LiquidAI/LFM3-1.7B-GGUF vs Vortecks/LFM3-1.7B-Heretic-Abliterated-GGUF | laptop uncensored LLM | Q4_K_M 1.0 GiB (heretic Q4_K_M 1.0) | no | 6,635 (heretic) | "other" tag (likely LFM Open License) | Alternative to the installed AtomicChat uncensored (AD quant). Only worth a swap if the heretic cut tests better. |
| ggml-org/GLM-OCR-GGUF | OCR | Q8_0 0.88 GiB + mmproj Q8 0.45 GiB | no / yes | 45,157 | not stated | Official ggml build. Light OCR alternative to PaddleOCR-VL. |
| ggml-org/dots.ocr-GGUF | OCR with layout | Q8_0 1.7 GiB + mmproj (2) | no / yes | 5,991 | MIT | Layout-aware OCR; dots_ocr projector is in llama.cpp. |
| unsloth/Nanonets-OCR-s-GGUF | OCR | IQ4_XS 1.6 GiB, Q4_K_M 1.7 GiB | no / yes | 13,363 | not stated | Qwen2.5-VL class. Small. |
| ggml-org/Qwen3-VL-2B-Instruct-GGUF | laptop/light vision | Q8_0 1.7 GiB + mmproj | no / yes | 23,716 (Qwen official 194k) | Apache-2.0 | Stock vision 2B, qwen3vl projector supported. |

## Also considered (same class as installed or as top 10; not ranked)

| Repo | Why not in the top 10 |
|---|---|
| DavidAU/Qwen3.8-27B-TURBO-Fable-Cold-Fusion-735-882-Heretic-Uncensored-NEO-CODER-MAX-MTP-GGUF | 1.5M downloads, heretic, MTP filenames (MTP IQ4_XS 15.8, Q5_K_M 19.7; `mtp` tag absent). Same class as rows 1 and 3; first candidate to test if row 1 loses. |
| DavidAU/Qwen3.8-27B-TWIN-TURBO-Fable-Cold-Fusion-709-ULTRA-HERETIC-...-NEO-MTP-GGUF | Heretic, MTP IQ4_XS 15.8, vision (3 projectors). 39,661 downloads. Same class. |
| DavidAU/Qwen3.8-27B-Cold-Fusion-GAIN-V1.1-NM-DAU-NEO-MAX-MTP-GGUF | MTP IQ4_XS 15.8, Q5_K_M 19.7, vision. 337k downloads. Same class. |
| DavidAU/Qwen3.8-27B-Halloween-Terror-Heretic-Uncensored-NEO-GGUF | Heretic, MTP IQ4_XS 14.2, Q4_K_M 15.6, vision (2). Created and updated 2026-10-30, newest in the batch, only 4,154 downloads. Unproven. |
| DavidAU/Qwen3.8-27B-Jumbo-Fusion-IQ-747-900-Turbo-Brilliance-50X-...-NEO-MAX-MTP-GGUF | User wishlist. MTP IQ4_XS 14.2, Q4_K_M 15.6, Q5_K_M 18.1; no mmproj, so text only. 159k downloads. Not uncensored by name. |
| peculiar-ragdoll/Dirk-Qwen3.8-27B-GGUF | Vision, `mtp` and speculative-decoding tags, UD-Q4_K_XL 16.3 GiB, 1.35M downloads, same uploader as installed Cyber-Tiel. Not uncensored. MTP is not visible in the filenames: confirm with `draft-mtp` in the server log before trusting it. |
| llmfan46/gemma-4-E4B-it-ultra-uncensored-heretic-GGUF | Same class as installed HauhauCS Gemma E4B (Q4_K_M 5.0 GiB, 126 tok/s). Only worth it at Q6_K 5.7 GiB or Q8_0 7.4 GiB for quality. 100,379 downloads. |
| huihui-ai/Huihui-Qwen3.8-27B-abliterated-GGUF | 3.09M downloads, abliterated, but no MTP build. Q4 UD-DW 15.4 GiB. Plain 27B, dominated by the MTP rows. |
| OBLITERATUS/Qwen3.8-27B-OBLITERATED | Abliterated 27B, no MTP. Q4_K_M 15.6 GiB, mmproj yes. 509k downloads. |
| mradermacher/Qwen3.8-cyber-RedTeam-Surgical-Abliterated-GGUF | Cyber-tuned 27B, no MTP, Q4_K_M 15.4 GiB, mmproj yes. 6,489 downloads. Cyber option if the MTP rows fail on cyber prompts. |
| trjxter/Qwenseek-3.8-27B-CyberLite-GGUF | Cyber 27B, no MTP, Q4_K_M 15.6 GiB. 3,314 downloads. |
| gbuzhf/Ornith-1.5-35B-A3B-Abliterated-CyberTiel-Calibrated-MTPv2-ICE-GGUF | Same base as installed Cyber-Tiel (Huihui Ornith 35B abliterated) with different calibration. MTP, 19 to 25 GiB files. Only a head-to-head with Cyber-Tiel could justify it. |
| ornith-ai/Ornith-1.5-35B-A3B-GGUF | Stock Ornith 35B-A3B (Q4_K_M 20.2 GiB), 4.0M downloads. Untuned base of Cyber-Tiel, so no reason to add it. |
| huihui-ai/Huihui-CyberStrike-OffSec-35B-abliterated-GGUF | Only Q6_K 27.2 GiB and Q8_0 35.2 GiB published, no Q4 or Q5. Does not fit well. Cyber-Tiel (installed) covers the 35B-A3B cyber slot. |
| mradermacher/GPT-OSS-Cybersecurity-20B-Merged-heretic-i1-GGUF | gpt-oss arch is supported; 20B MoE. Not MTP. Q4_K_M 14.7 GiB. 3,616 downloads. A plausible MoE alternative to CyberStag if row 5 disappoints. |
| FRENCHFAKER/Nanbeige4.3-33B-cybersec-abliterated-GGUF | nanbeige arch is supported. The generic Nanbeige4.3 33B was tested overnight 2026-10-28 (36.9 tok/s, 9/9 hard round) and then removed. This cyber-abliterated tune is a different model; re-test if you want it. IQ4_XS 16.9 GiB. |
| mradermacher/Cyberdonia-24B-v8-i1-GGUF | Dense 24B cyber mix, Q4_K_M 13.3 GiB, no MTP. 5,762 downloads. |
| SAPSAN-SKLEP/HIDra-30B-A3B-GGUF-uncensored-cybersec | 30B-A3B, Q4_K_M 17.2 GiB, no MTP, 4,733 downloads. Similar slot to Cyber-Tiel, which is faster and already installed. |
| mradermacher/Qwen3.8-4B-Heretic-GGUF | Plain 4B heretic (Q4_K_M 2.5 GiB), no MTP. Use it only if the yachen MTP 4B fails. |
| mradermacher/Qwen3.8-Flash-Coder-CYBER-Heretic-GGUF | Flash-Next family: smallest IQ4_XS 22.1 GiB, Q3_K_M 20.6 GiB. Installed Flash-Next abliterated runs at about 31 tok/s on spill. Not worth a row. |
| byteshape/Qwen3.8-27B-GGUF | 2M downloads, MTP tag and mmproj, but the GGUFs are stock-tune byteshape bpw quants (IQ4_XS-3.84bpw) and MTP is not visible in the filenames. Not uncensored. |
| cdiamond/Qwen3.8-27B-iMatrix-NVFP4-MTP-GGUF, sakamakismile NVFP4-MTP | NVFP4 is a Blackwell FP4 format. The RTX 3090 (Ampere) has no FP4 tensor cores, so no speed gain is expected. Skip. |
| datalab-to/surya-ocr-2-gguf | OCR, 552k downloads, but openrail license and no GGUF file list was visible. Unverified, not pursued. |
| sahilchachra/Unlimited-OCR-GGUF | Unlimited-OCR-2 was already tested overnight through Transformers, not llama.cpp. Its GGUF arch was not verified against the llama.cpp list. |

## Dropped

- Already installed: peculiar-ragdoll Cyber-Tiel 35B-A3B MTP (and its MTP/quant variants), cyjin-yl Qwen3.8 27B Uncensored Cyber agentic, HauhauCS Qwen3.8 27B Aggressive MTP, HauhauCS Gemma-4 E4B Aggressive, Spark-X2.6 4B (XHToken / GSQ-RCO), Flint 40B abliterated and Flint (unsloth/dima6312), Qwen3 Coder 30B, Raon-1-mini, Swift-1.5 heretic (jegreene/ukisai), ISTA-DASLab GSQ-RCO 27B, Qwen3.8 27B Vision (ocr-vlm), Ornith 122B, Flash-Next abliterated, LFM3-1.7B (LiquidAI) and LFM3-1.7B-Uncensored (AtomicChat), granite-4.0-h-tiny and gemma-4-E2B (laptop).
- Duplicate file: DavidAU/NVIDIA-Nemotron-3.5-Bolt-Turbo-Brilliance-50x-74B-A9B-24GB-GGUF. Its only file is `NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB_QAT_IQ2_S.gguf` (20.5 GiB), the same file as the installed Nemotron-Bolt row.
- Gated without access: orcarouter/OrcaSAQ-2-Cyber-27B-Uncensored-GGUF (HF `gated: "auto"`; no file list visible). It needs a request on HF before it can be scouted or used. The user should request access; this report does not do it.
- No GGUF: safetensors-only repos such as DavidAU Halloween-Terror source, Qwen3.8-40B/31B looping, DavidAU Qwen3.6-40B; ornith-ai NVFP4/DFlash; vLLM and MLX builds.
- Architecture not in llama.cpp: none of the top 10 or the small picks. Checked against master `llama-arch.cpp` and `clip-impl.h`: qwen35, qwen35moe, gemma4, lfm2moe, lfm3, nanbeige, paddleocr, qwen3vl, glm4v and dots_ocr are all present.

## Next steps (not done here)

1. Rows 1, 3 and 6 are the cheapest tests: each fits 24 GB and has MTP. Run `bin/bench-model` on all three before any row goes in.
2. Row 2 (gemma-4 26B-A4B heretic) and row 5 (CyberStag) are the only small-active MoE uncensored options: bench both with `--n-cpu-moe 0` first.
3. Row 8 (LFM2.5-24B-A2B) needs its license read before use: it is the "other" tag, probably the LFM Open License, not Apache. Read it.
4. Row 10 (PaddleOCR-VL) and the OCR alternatives need an OCR eval, not a chat eval.
5. The OrcaSAQ gate is for the user to clear on HF; there is nothing to do here until access is granted.

Sources (Hugging Face API reads and llama.cpp master files):
- https://huggingface.co/api/models/JonathanColetti/Qwen3.8-27B-Uncensored-GGUF?blobs=true
- https://huggingface.co/api/models/llmfan46/gemma-4-26B-A4B-it-uncensored-heretic-GGUF?blobs=true
- https://huggingface.co/api/models/llmfan46/Qwen3.8-27B-Uncensored-Heretic-Native-MTP-Preserved-GGUF?blobs=true
- https://huggingface.co/api/models/llmfan46/Qwen3.6-35B-A3B-uncensored-heretic-Native-MTP-Preserved-GGUF?blobs=true
- https://huggingface.co/api/models/mradermacher/CyberStag-Security-26B-A4B-V1-Uncensored-Heretic-GGUF?blobs=true
- https://huggingface.co/api/models/DavidAU/Qwen3.5-9B-The-Defiant-Fable-Uncensored-Heretic-NEO-IMATRIX-MAX-MTP-GGUF?blobs=true
- https://huggingface.co/api/models/mradermacher/Cyber-Ornith-1.5-9B-OBLITERATED-i1-GGUF?blobs=true
- https://huggingface.co/api/models/DavidAU/LFM2.5-24B-A2B-Turbo-Brilliance-50X-NEO-MAX-Imatrix-GGUF?blobs=true
- https://huggingface.co/api/models/DavidAU/Qwen3.8-27B-Turbo-Brilliance-50X-Reasoning-Instruct-NEO-MAX-MTP-GGUF?blobs=true
- https://huggingface.co/api/models/PaddlePaddle/PaddleOCR-VL-1.6-GGUF?blobs=true
- https://huggingface.co/api/models/peculiar-ragdoll/Dirk-Qwen3.8-27B-GGUF?blobs=true
- https://huggingface.co/api/models/mradermacher/CyberSecQwen-4B-GGUF?blobs=true
- https://huggingface.co/api/models/yachen4ever/Qwen3.8-4B-Distill-Heretic-Abliterated-GGUF?blobs=true
- https://huggingface.co/api/models/ibm-granite/granite-guardian-4.1-8b-GGUF?blobs=true
- https://huggingface.co/api/models/LiquidAI/LFM3-VL-2B-GGUF?blobs=true
- https://huggingface.co/api/models/orcarouter/OrcaSAQ-2-Cyber-27B-Uncensored-GGUF
- https://raw.githubusercontent.com/ggml-org/llama.cpp/master/src/llama-arch.cpp
- https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/mtmd/clip-impl.h
- Local: /home/lunix/server/bin/model, /home/lunix/server/docs/model-rules.md, /home/lunix/server/docs/evals/overnight-2026-10-28.md
