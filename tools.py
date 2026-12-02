import json
import os
from programs.bDataLoader import bDataLoader
from programs.Skyrmion_Handler import calc_q, sk_position_and_radius_q
from programs.ArrayPlotter import plot_with_sns, plot_with_sns_scalar

DATA_DIR = "data"
PLOTS_DIR = "plots"
MAX_CACHED_LOADERS = 50

# Cached bDataLoader instances keyed by run name
LOADERS: dict[str, bDataLoader] = {}
VALID_COMPONENTS = {"x", "y", "z", "q"}

def get_loader(run_name: str) -> bDataLoader:
    """Gives a cached bDataLoader or creates it beforehand."""
    if run_name in LOADERS:
        return LOADERS[run_name]

    loader = bDataLoader(run_name, data_dir=DATA_DIR)
    # loader.timelist = [
    #     loader.timestart + i * loader.timestep
    #     for i in range(len(loader.data_list))
    # ]

    if len(LOADERS) < MAX_CACHED_LOADERS:
        LOADERS[run_name] = loader

    return loader


def list_runs() -> str:
    """List available simulation runs in data/, cache their DataLoaders, and return grid size, step count, and parameters."""
    if not os.path.isdir(DATA_DIR):
        return f"No '{DATA_DIR}' folder found."

    run_names = [
        d for d in sorted(os.listdir(DATA_DIR))
        if os.path.isdir(os.path.join(DATA_DIR, d))
    ]
    if not run_names:
        return "No runs found."

    runs_info = {}
    for name in run_names:
        loader = get_loader(name)
        runs_info[name] = {
            "Lx": loader.Lx,
            "Ly": loader.Ly,
            "num_steps": len(loader.data_list),
            "parameters": loader.parameter_dict,
        }

    return json.dumps(runs_info, indent=2)


def skyrmion_info(run_name: str, step_index: int = 0) -> str:
    """Calculate total topological charge, skyrmion position (x, y), and radius for a given step.
    Uses the cached DataLoader for the run and returns None if no skyrmion is detected.
    """
    loader = get_loader(run_name)
    if step_index < 0 or step_index >= len(loader.data_list):
        return f"Invalid step_index {step_index}. Valid range: 0..{len(loader.data_list) - 1}."

    field = loader.get_vectorfield(loader.data_list[step_index])
    q, qtot = calc_q(field)
    x, y, r = sk_position_and_radius_q(q)
    not_detected = x is None or y is None or r is None
    return json.dumps({
        "run_name": run_name,
        "step_index": step_index,
        "q_total": float(qtot),
        "skyrmion_not_detected": not_detected,
        "x": None if x is None else float(x),
        "y": None if y is None else float(y),
        "radius": None if r is None else float(r),
    })


def show_step(
    run_name: str,
    step_index: int = 0,
    component: str = "z",
) -> str:
    """Display a plot of a vectorfield component ('x', 'y', 'z') or topological charge density for a step.
    Opens an interactive plot window without saving the image to disk.
    """
    if component not in VALID_COMPONENTS:
        return f"Invalid component '{component}'. Expected one of {sorted(VALID_COMPONENTS)}."
    loader = get_loader(run_name)
    if step_index < 0 or step_index >= len(loader.data_list):
        return f"Invalid step_index {step_index}. Valid range: 0..{len(loader.data_list) - 1}."

    field = loader.get_vectorfield(loader.data_list[step_index])
    if component in ["x", "y", "z"]:
        plot_with_sns(
            field,
            component=component,
            title=f"{run_name} #{step_index}",
            save=False,
            show=True,
        )
    else:
        q, _ = calc_q(field)
        plot_with_sns_scalar(
            q,
            title=f"{run_name} #{step_index}",
            save=False,
            show=True,
        )
    return "plotted."


def plot_step(
    run_name: str,
    step_index: int = 0,
    component: str = "z",
    title: str = "title",
    out_file: str = "plot.png",
) -> str:
    """Save a plot of a vectorfield component ('x', 'y', 'z') or topological charge density to plots/.
    Uses the cached DataLoader for the run and saves the figure without opening a window.
    """
    if component not in VALID_COMPONENTS:
            return f"Invalid component '{component}'. Expected one of {sorted(VALID_COMPONENTS)}."
    loader = get_loader(run_name)
    if step_index < 0 or step_index >= len(loader.data_list):
        return f"Invalid step_index {step_index}. Valid range: 0..{len(loader.data_list) - 1}."

    field = loader.get_vectorfield(loader.data_list[step_index])
    os.makedirs(PLOTS_DIR, exist_ok=True)
    safe_name = os.path.basename(out_file)
    path = os.path.join(PLOTS_DIR, safe_name)

    # Get confirmation from user
    answer = input(f"save plot to '{path}' ? [y/N]: ")
    if answer.strip().lower() != 'y':
        return "The user declined this command."

    if component in ["x", "y", "z"]:
        plot_with_sns(
            field,
            component=component,
            title=title,
            save=True,
            savename=path,
            show=False,
        )
    else:
        q, _ = calc_q(field)
        plot_with_sns_scalar(
            q,
            title=title,
            save=True,
            savename=path,
            show=False,
        )

    return f"Saved plot to {path}"


TOOLS = {
    "list_runs": list_runs,
    "skyrmion_info": skyrmion_info,
    "plot_step": plot_step,
    "show_step": show_step,
}

TOOL_SCHEMAS = [
    {
    "type": "function",
    "function": {
        "name": "list_runs",
        "description": "List simulation runs in data/ with grid size, number of steps, and parameters, and cache their DataLoaders.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "skyrmion_info",
            "description": "Calculate skyrmion q_total, position (x, y), and radius for a step. If no skyrmion is detected, skyrmion_not_detected is true and x, y, and radius are null.",
            "parameters": {
                "type": "object",
                "properties": {
                    "run_name": {"type": "string",
                                 "description": "Name of the simulation run folder in data/",},
                    "step_index": {"type": "integer", "description": "0-based timestep index (default 0)"},
                },
                "required": ["run_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "plot_step",
            "description": "Without showing, save a plot of a vectorfield component (x, y, or z) or topological charge q to plots/",
            "parameters": {
                "type": "object",
                "properties": {
                    "run_name": {"type": "string"},
                    "step_index": {"type": "integer", "description": "0-based timestep index (default 0)"},
                    "component": {"type": "string", "description": "x, y, z, or q (default z)"},
                    "title": {"type": "string", "description": "title of the plot"},
                    "out_file": {"type": "string", "description": "Filename in plots/, e.g. z_0.png"},
                },
                "required": ["run_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "show_step",
            "description": "Visualize the plot of the vectorfield component (x, y, or z) or the topological charge density q. Use this when you want to visually inspect the data immediately.",
            "parameters": {
                "type": "object",
                "properties": {
                    "run_name": {"type": "string"},
                    "step_index": {"type": "integer", "description": "0-based timestep index (default 0)"},
                    "component": {"type": "string", "description": "x, y, z or q (default z)"},
                },
                "required": ["run_name"],
            },
        },
    },
]