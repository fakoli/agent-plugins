# Worked Example: Grounded Fact Sheet

Use this compact structure after Phase 1 research, *before* drafting lessons or HTML.

## Topic & Learner Goal
- **Topic:** Serving a 560B MoE model (`Ling-3.3-flash`) on a 2-GPU workstation.
- **Learner baseline:** Comfortable using models and reading CLI output; novice at GPU kernels, quantization math, and graph capture.
- **Familiar anchor:** Current daily model (`DeepSeek-V4.1-Flash` at `2.42 bpw` fits in `192 GiB` VRAM because `189 GiB` of Engram lookup tables live in RAM/NVMe).

## Verified Facts (with units & sources)
| Fact | Value | Source |
| --- | --- | --- |
| Local hardware | `2× 96 GiB` VRAM (`SM120`), `246 GiB` RAM (`~183 GiB` safe), `907 GiB` free disk | Live host check |
| Target total params | `~560B` (`~535B` in 512 routed experts, `0 GiB` Engram) | `config.json` + recipe math |
| Upstream recipe limit | `world_size ∈ {4, 8, 16}`, Block-FP8 (`528 GiB` stored, `~540 GiB` VRAM) | `recipes/ling33/recipe.py` |
| Reusable building blocks | `deepseek41/trellismx.py`, `components/tiered_moe_offload.py` | Repo search |
| Key numeric quirk | SwiGLU clamp `limit=10.0` on layers `64..71`, unclamped on `0..63` | `recipes/ling33/moe.py` |

## Change Boundary (Edit vs Leave Alone)
- **Edit (5 areas):** `recipe.py`, `weights.py`, `moe.py`, `bootstrap.py + decoder.py`, parity check + signing.
- **Leave untouched:** `kda.py`, `mla.py`, `indexer.py`, `rotary.py`, `pool.py`, `state.py`.

## Novice Hurdles & Misconceptions
1. Assuming a `560B` model needs a GPU cluster to quantize (false — 1 MoE layer is only `~8 GiB` in FP8).
2. Assuming "kernel wiring" means writing raw CUDA/PTX from scratch (false — existing repo kernels can be adapted).
3. Forgetting CUDA graph rules (dynamic `torch.empty()` or tensor-dependent Python `if` breaks capture).
4. Debugging on all 72 layers instead of testing a 2-layer slice in ~30 seconds.
