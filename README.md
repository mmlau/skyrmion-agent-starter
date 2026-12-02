# Local Agentic AI for Skyrmion Simulation Analysis (Learning Starter)

A small, local **Agentic AI** starter project in Python built to explore tool calling with an LLM over numerical spin/vectorfield simulation data—specifically 2D magnetic vectorfields, topological charge density, skyrmion position/radius estimates, and quick visual inspection.

> **Disclaimer / Scope:** This repository is **not** a finished, production-ready scientific tool. It is intended as **inspiration and a practical starting point** for researchers or developers who want to experiment with letting an LLM inspect and explain simulation results via tools. You will almost certainly need to adapt the data loader, physics routines, and tool definitions to your own simulation output format and domain conventions.

---

## Why Build This?

* **Full control over tools & execution:** You decide explicitly which tools the model can access and invoke. Because this comes from research work, you likely have specialized domain tools and analysis routines—writing your own wrapper lets you expose those exact specialized tools rather than relying on generic built-ins. Many researchers face the same situation when trying to connect custom scientific code to an LLM.
* **Full local control:** Runs against a local OpenAI-compatible endpoint (such as [Ollama](https://ollama.com/)) so your simulation data, prompts, and session logs stay on your machine.
* **Hands-on learning & practice:** Building a minimal tool-calling loop, writing clear tool schemas, and seeing where a smaller local model (like `qwen3:4b-instruct`) succeeds or stumbles is one of the fastest ways to learn agentic workflows.
* **Grounding guardrails:** The system prompt explicitly nudges the assistant to rely on tool outputs rather than inventing numbers or claiming facts not present in the data.

---

## Project Structure

```text
.
├── agent.py                  # Interactive CLI loop, Ollama/OpenAI client, Markdown session logger
├── tools.py                  # Tool implementations & JSON function schemas exposed to the model
├── programs/
│   ├── __init__.py
│   ├── bDataLoader.py        # Loads parameters.txt and 3D vectorfield binaries from data/<run>/
│   ├── Skyrmion_Handler.py   # Computes topological charge density q, center of mass, and radius
│   └── ArrayPlotter.py       # Seaborn/Matplotlib heatmaps and contour helpers
├── data/                     # Simplified sample simulation runs (from PhD work)
│   └── <sample_run>/
│       ├── parameters.txt
│       └── <binary_files>
├── plots/                    # Plots saved via plot_step (created on demand)
└── sessions/                 # Saved Markdown chat/tool logs (includes an example session)
```

---

## Prerequisites & Setup with `uv`

1. **Install `uv`** (if not already installed): see the [uv documentation](https://docs.astral.sh/uv/).
2. **Install and run a local LLM runtime** (e.g., Ollama) serving a tool-capable model such as `qwen3:4b-instruct` (default in `agent.py`).
3. **Create the environment and install dependencies with `uv`:**

```bash
uv sync
```

### Optional Environment Variables

`agent.py` uses sensible defaults for a local Ollama server and can be overridden via environment variables:

* `OLLAMA_MODEL` (default: `qwen3:4b-instruct`)
* `OLLAMA_BASE_URL` (default: `http://localhost:11434/v1`)
* `OLLAMA_API_KEY` (default: `ollama`)

---

## Included Sample Data & Example Session

* **Sample data (`data/`):** Includes a few simplified sample datasets adapted from my PhD simulation work so you can try the commands right away without setting up a full production pipeline first. Check the exact binary layout and `parameters.txt` keys (`Lx`, `Ly`, `TSTART`, `TSTEPS`, `J`) in `programs/bDataLoader.py` before plugging in your own runs.
* **Example session (`sessions/`):** Contains a pre-recorded Markdown session log showing how user prompts, tool calls, and assistant responses look in practice. New interactive runs create timestamped logs under `sessions/`.

---

## Running the Agent

Start the interactive CLI from the repository root with `uv`:

```bash
uv run python agent.py
```

Available tools exposed to the model:

* `list_runs` — Lists simulation folders under `data/`, reads metadata/parameters, and caches loaders.
* `skyrmion_info` — Computes total topological charge `q_total` and estimated skyrmion `(x, y)` position and radius for a given `run_name` and `step_index`.
* `show_step` — Opens an interactive Matplotlib/Seaborn plot for component `x`, `y`, `z`, or topological charge density `q`.
* `plot_step` — Saves a plot under `plots/` (with a CLI confirmation prompt before writing to disk).

---

## Adapting to Your Own Simulation Data

If you fork or adapt this for your own project, start here:

1. **`programs/bDataLoader.py`:** Update how parameters are parsed, how binary/HDF5/Zarr/NumPy files are read and reshaped, and how special cases (such as sublattice downsampling when `J < 0`) are handled.
2. **`programs/Skyrmion_Handler.py`:** Replace or refine the topological charge, skyrmion detection threshold (`|Q_tot| < 1e-2`), position, and radius definitions to match your grid spacing, boundary conditions, and physics conventions.
3. **`tools.py` & `agent.py`:** Add your own domain-specific tools (e.g., time-series summaries or parameter comparisons) and tune `SYSTEM_PROMPT` so the model knows the exact physical meaning of your variables.

---

## Limitations & Notes

* **Small local models make mistakes:** Smaller models can occasionally misformat arguments, pick suboptimal parameters, or misinterpret edge cases—treat outputs as a starting point and verify important numbers directly against your analysis code.
* **Interactive prompts inside tools:** `plot_step` uses a terminal `input()` confirmation prompt and `show_step` opens GUI windows, which assumes an interactive local desktop session.