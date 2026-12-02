import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

def _resolve_component(component: str | int) -> int:
    """resolve which component of the vectorfield should be plotted
    """
    mapping = {"x": 0, "y": 1, "z": 2}
    if isinstance(component, str):
        if component not in mapping:
            raise ValueError(f"Unknown component '{component}'. Expected 'x', 'y', 'z', or an int.")
        return mapping[component]
    return int(component)


def _finalize_heatmap(
    ax: plt.Axes,
    title: str | None,
    titlesize: int,
    save: bool,
    savename: str,
    show: bool,
) -> None:
    """finalized heatmap
    """
    ax.invert_yaxis()
    ax.axis("equal")
    ax.set_yticks([])
    ax.set_xticks([])

    if title is not None:
        plt.title(title, fontsize=titlesize)

    if save:
        plt.savefig(savename, bbox_inches="tight")

    if show:
        plt.show()
    else:
        plt.close()

def plot_with_sns(
    A: np.ndarray,
    component: str | int = "z",
    title: str | None = None,
    titlesize: int = 16,
    save: bool = False,
    savename: str = "empty",
    show: bool = True,
) -> None:
    """Plot a single component of a 3D vectorfield as a heatmap."""
    c = _resolve_component(component)
    ax = sns.heatmap(A[:, :, c].T)
    _finalize_heatmap(ax, title=title, titlesize=titlesize, save=save, savename=savename, show=show)


def plot_with_sns_scalar(
    A: np.ndarray,
    title: str | None = None,
    titlesize: int = 16,
    save: bool = False,
    savename: str = "empty",
    show: bool = True,
    cutoff: bool = False,
    vmin: float = 0.0,
    vmax: float = 0.0,
) -> None:
    """Plot a 2D scalar field as a heatmap."""
    if cutoff:
        low = -abs(vmax) if vmin == 0.0 else vmin
        high = abs(vmax) if vmax != 0.0 else -low
        ax = sns.heatmap(A.T, vmin=low, vmax=high)
    else:
        ax = sns.heatmap(A.T)

    _finalize_heatmap(ax, title=title, titlesize=titlesize, save=save, savename=savename, show=show)