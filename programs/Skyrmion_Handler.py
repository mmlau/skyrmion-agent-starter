import numpy as np


def calc_q(A: np.ndarray) -> tuple[np.ndarray, float]:
    """Return the topological charge density q and total topological charge Qtot."""
    dxA = np.gradient(A, axis=0)
    dyA = np.gradient(A, axis=1)

    temp = np.cross(dxA, dyA, axis=-1)
    q = np.einsum("ijk,ijk->ij", A, temp) / (4 * np.pi)
    qtotal = float(np.sum(q))

    return q, qtotal


def sk_position(
    q: np.ndarray,
    Qtot: float | None = None,
) -> tuple[float | None, float | None]:
    """Calculate the skyrmion position as center of mass of the topological charge density.

    Returns (None, None) if no skyrmion is detected (|Qtot| < 1e-2).
    """
    if Qtot is None:
        Qtot = float(np.sum(q))

    if abs(Qtot) < 1e-2:
        return None, None

    Nx, Ny = q.shape
    qx = 0.0
    qy = 0.0

    for ix in range(Nx):
        for iy in range(Ny):
            iq = float(q[ix, iy])
            qx += iq * ix
            qy += iq * iy

    return qx / Qtot, qy / Qtot


def sk_radius(
    q: np.ndarray,
    q_tot: float | None = None,
    x_pos: float | None = None,
    y_pos: float | None = None,
) -> float | None:
    """Calculate the skyrmion radius from the topological charge density.

    Returns None if no skyrmion is present (|Q_tot| < 1e-2).
    """
    if q_tot is None:
        q_tot = float(np.sum(q))

    if abs(q_tot) < 1e-2:
        return None

    if x_pos is None or y_pos is None:
        x_pos, y_pos = sk_position(q, Qtot=q_tot)
        if x_pos is None or y_pos is None:
            return None

    x_idx, y_idx = np.indices(q.shape, dtype=float)
    weights = q ** 2
    prf = float(np.sum(weights))
    if prf == 0.0:
        return None

    r2 = (x_idx - x_pos) ** 2 + (y_idx - y_pos) ** 2
    return float(np.sqrt(np.sum(weights * r2) / prf))


def sk_position_and_radius_q(
    q: np.ndarray,
) -> tuple[float | None, float | None, float | None]:
    """Calculate skyrmion position (x, y) and radius from topological charge density."""
    q_tot = float(np.sum(q))
    x_pos, y_pos = sk_position(q, Qtot=q_tot)
    if x_pos is None or y_pos is None:
        return None, None, None

    radius = sk_radius(q, q_tot=q_tot, x_pos=x_pos, y_pos=y_pos)
    return x_pos, y_pos, radius