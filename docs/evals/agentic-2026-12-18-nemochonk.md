# Agentic head-to-head 2026-12-18: nemochonk-95b vs qwen4-35b & swift15-heretic (p620)

Suite: `evals/agentic/` (14 tasks; coding + research run as tool-calling agents in a `bwrap` sandbox, no network).
`nemochonk-95b` run on `p620:8000` (`synthetic0x/NemoChonk-Nano-95B-A7B-Heretic-GGUF` `MXFP4_MOE`, custom Zen 2 + `sm_86` LTO `llama.cpp` + PR `#35025`, `15.1 GiB` GPU MoE cache, `share=0.70`, `MTP-2`, default `reasoning_effort=high`).
Raw outputs: `evals/agentic/out-20261218/` (compared against `evals/agentic/out-20261213/`).

*Grader note:* `school-area` printed `\frac{9}{2}` in LaTeX on both `nemochonk-95b` runs (mathematically exact `4.5`; the regex parser only handles plain `9/2`, same parser quirk fixed in the 2026-12-13 comparison for `swift15`). Adjusted school scores count `\frac{9}{2}` as correct.

| | `qwen4-35b` (`IQ3_XXS`) | `swift15-heretic` | `nemochonk-95b` (`MXFP4_MOE`, high) |
|---|---|---|---|
| **Agentic coding (3 tasks × 2)** | **6.00/6**, 152 s | 5.40/6, 454 s | **5.83/6**, 559 s *(5/6 perfect; `code-log-report` run 1 missed `unique_ips`)* |
| **Research with search tool (2×2)** | **4.00/4**, 35 s | **4.00/4**, 97 s | **4.00/4**, 93 s |
| **School numeric + C + transistor (11 runs)** | 8.86/11 *(C run 2 failed compile; transistor 206w > 200w)* | 10.71/11 | **11.00/11 PERFECT** *(7/7 C both runs, all math exact, transistor 146w)* |
| **Writing, word limits (3 tasks)** | **3/3**, 12 s | **3/3**, 32 s | **3/3**, 35 s |
| **Total wall time** | **267 s** | 693 s | 783 s *(~2.9× slower; includes ~35 s cold load on run 1 & `reasoning_effort=high`)* |
| **Broken tool calls** | 1 | **0** | 2 |

## Writing quality notes (`nemochonk-95b` vs `qwen4-35b`)
- **Transistor explanation:** `nemochonk-95b` stayed well within the 200-word limit (146 words) with clear NPN / 0.7 V / saturation / tap analogy + misconception; `qwen4-35b` had good base-resistor detail but busted the limit (206 words).
- **README rewrite:** `nemochonk-95b` clearly better — kept every step cleanly, including `docker compose logs -f app` (which `qwen4-35b` dropped).
- **Teacher email:** `nemochonk-95b` tighter (83w vs 114w), though both proposed a weekend date (Dec 19/20, 2026 is Sat/Sun).
- **Op-ed:** `qwen4-35b` had a punchier, more natural editorial voice; `nemochonk-95b` was well-structured but slightly more formal.

## Verdict
- **`nemochonk-95b` is the accuracy king on `p620`:** the **only model to ace 11/11 on school math/physics/C** (including **7/7 on the C program both runs** where both `qwen4-35b` and `swift15` slipped), **4/4 research**, **5.83/6 coding**, and cleaner technical instruction-following (`README`, word limits).
- **`qwen4-35b` stays the speed king for rapid multi-turn coding loops:** **6/6 coding in 152 s** vs 559 s (3.7× faster wall time on multi-turn tool chains, mainly due to 4k vs 747 tok/s prefill + 153 vs 81 tok/s decode + shorter reasoning chains).
- **Ideal pairing on `p620`:** `qwen4-35b` for fast interactive agentic coding loops; `nemochonk-95b` whenever you want maximum reasoning, math/science, C/systems accuracy, or careful instruction following.
