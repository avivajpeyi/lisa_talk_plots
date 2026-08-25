"""Small frequency-domain wrapper around the study's PyTDI combinations.

This module does not reimplement TDI algebra.  It evaluates the public
``components`` of PyTDI's X2/Y2/Z2 combinations for constant light-travel
times, then projects independent per-MOSA test-mass and OMS spectra through
those combinations.  The result is the same linear covariance projection used
by SEGWO, but is exposed here so the six underlying ASDs can be varied
continuously for the A2 animation.
"""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np
from lisaconstants import c
from lisaconstants.indexing import LINKS, MOSAS
from pytdi import LISATDICombination
from pytdi.michelson import X2_ETA, Y2_ETA, Z2_ETA


FS = 0.5
OMS_FKNEE = 2.0e-3
TM_FKNEE = 0.4e-3
LASER_FREQ = 2.816e14
NOMINAL_LTT = 8.3

# noise5a values copied from the simulation metadata and the existing
# lisa_logpspline/src/segwo.py reference builder.  The ordering is LINKS/MOSAS:
# [12, 23, 31, 13, 32, 21].
TM_ASD_REALISTIC = np.asarray(
    [
        3.2987207830707333e-15,
        2.2068318236082305e-15,
        4.799588250657558e-15,
        3.711602738525377e-15,
        4.271678793058393e-15,
        4.467581058832328e-15,
    ]
)
OMS_ASD_REALISTIC = np.asarray(
    [
        1.3592816495174599e-11,
        1.1705105384539884e-11,
        1.1098305430366561e-11,
        9.41502170206022e-12,
        1.0832545004320958e-11,
        7.6801489202984e-12,
    ]
)

# noise4a symmetric design levels from lisa_logpspline/src/load_data.py.
TM_ASD_SYMMETRIC = np.repeat(2.4e-15, 6)
OMS_ASD_SYMMETRIC = np.repeat(7.9e-12, 6)

M_AET = np.asarray(
    [
        [-1.0 / np.sqrt(2.0), 0.0, 1.0 / np.sqrt(2.0)],
        [1.0 / np.sqrt(6.0), -2.0 / np.sqrt(6.0), 1.0 / np.sqrt(6.0)],
        [1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0)],
    ]
)


def _tm_model_psd(freq: np.ndarray, asd: float) -> np.ndarray:
    """Existing noise5a test-mass filter approximation."""
    asd = asd / 2.0
    fmin = float(freq[0])
    z = np.exp(-2.0 * np.pi * fmin / FS) * np.exp(-2j * np.pi * freq / FS)
    digital = np.abs((2.0 * np.pi * fmin) / (1.0 - z)) ** 2 / (FS * fmin) ** 2
    high = (2.0 * asd * LASER_FREQ / (2.0 * np.pi * c)) ** 2 * digital
    low = (
        (2.0 * asd * LASER_FREQ * TM_FKNEE / (2.0 * np.pi * c)) ** 2
        * digital
        * np.abs(1.0 / (1.0 - np.exp(-2j * np.pi * freq / FS))) ** 2
        * (2.0 * np.pi / FS) ** 2
    )
    return high + low


def _oms_model_psd(freq: np.ndarray, asd: float) -> np.ndarray:
    """Existing noise5a OMS filter approximation."""
    fmin = float(freq[0])
    z = np.exp(-2.0 * np.pi * fmin / FS) * np.exp(-2j * np.pi * freq / FS)
    digital = np.abs((2.0 * np.pi * fmin) / (1.0 - z)) ** 2 / (FS * fmin) ** 2
    high = (asd * FS * LASER_FREQ / c) ** 2 * np.sin(2.0 * np.pi * freq / FS) ** 2
    low = (2.0 * np.pi * asd * LASER_FREQ * OMS_FKNEE**2 / c) ** 2 * digital
    return high + low


def _eta_combinations() -> list[LISATDICombination]:
    eta: dict[int, LISATDICombination] = {}
    eta[12] = LISATDICombination(
        {"N_tm_21": [(1, ["D_12"])], "N_tm_12": [(1, [])], "N_oms_12": [(1, [])]}
    )
    eta[23] = eta[12].rotated()
    eta[31] = eta[23].rotated()
    eta[13] = eta[12].reflected(1)
    eta[21] = eta[23].reflected(2)
    eta[32] = eta[31].reflected(3)
    return [eta[int(link)] for link in LINKS]


def _response_matrix(
    freq: np.ndarray,
    inputs: Iterable[str],
    outputs: Iterable[LISATDICombination],
    ltts: np.ndarray,
) -> np.ndarray:
    """Evaluate PyTDI delay polynomials as a complex response matrix."""
    inputs = list(inputs)
    outputs = list(outputs)
    ltt_map = {int(link): float(value) for link, value in zip(LINKS, ltts, strict=True)}
    response = np.zeros((freq.size, len(outputs), len(inputs)), dtype=np.complex128)
    for out_index, combination in enumerate(outputs):
        for in_index, measurement in enumerate(inputs):
            polynomial = combination.components.get(measurement, [])
            value = np.zeros(freq.size, dtype=np.complex128)
            for factor, operators in polynomial:
                delay = 0.0
                for operator in operators:
                    link = int(operator.split("_")[1])
                    delay += ltt_map[link] if operator.startswith("D") else -ltt_map[link]
                value += np.asarray(factor) * np.exp(-2j * np.pi * freq * delay)
            response[:, out_index, in_index] = value
    return response


def xyz_covariance(
    freq: np.ndarray,
    tm_asds: np.ndarray,
    oms_asds: np.ndarray,
    *,
    ltts: np.ndarray | None = None,
) -> np.ndarray:
    """Second-generation XYZ covariance for arbitrary six-MOSA ASD levels."""
    freq = np.asarray(freq, dtype=float)
    if freq.ndim != 1 or freq.size < 2 or np.any(freq <= 0.0):
        raise ValueError("freq must be a positive one-dimensional grid")
    tm_asds = np.asarray(tm_asds, dtype=float)
    oms_asds = np.asarray(oms_asds, dtype=float)
    if tm_asds.shape != (6,) or oms_asds.shape != (6,):
        raise ValueError("tm_asds and oms_asds must each have six entries")
    ltts = np.repeat(NOMINAL_LTT, 6) if ltts is None else np.asarray(ltts, dtype=float)

    noise_names = [f"N_tm_{int(mosa)}" for mosa in LINKS] + [
        f"N_oms_{int(mosa)}" for mosa in LINKS
    ]
    eta_names = [f"eta_{int(mosa)}" for mosa in LINKS]
    noise_to_eta = _response_matrix(freq, noise_names, _eta_combinations(), ltts)
    eta_to_xyz = _response_matrix(freq, eta_names, [X2_ETA, Y2_ETA, Z2_ETA], ltts)
    noise_to_xyz = np.einsum("foe,fei->foi", eta_to_xyz, noise_to_eta, optimize=True)

    source_psd = np.stack(
        [_tm_model_psd(freq, a) for a in tm_asds]
        + [_oms_model_psd(freq, a) for a in oms_asds],
        axis=-1,
    )
    covariance = np.einsum(
        "fci,fi,fdi->fcd", noise_to_xyz, source_psd, noise_to_xyz.conj(), optimize=True
    )
    covariance[:, range(3), range(3)] = covariance[:, range(3), range(3)].real
    return covariance


def aet_covariance(covariance_xyz: np.ndarray) -> np.ndarray:
    """Rotate a frequency-indexed XYZ covariance to orthonormal A/E/T."""
    return np.einsum(
        "ai,fij,bj->fab", M_AET, covariance_xyz, M_AET, optimize=True
    )


def coherence(covariance: np.ndarray) -> dict[str, np.ndarray]:
    """Pairwise magnitude-squared coherence for a 3x3 covariance sequence."""
    labels = ("12", "23", "13")
    pairs = ((0, 1), (1, 2), (0, 2))
    result: dict[str, np.ndarray] = {}
    for label, (i, j) in zip(labels, pairs, strict=True):
        denom = covariance[:, i, i].real * covariance[:, j, j].real
        result[label] = np.clip(np.abs(covariance[:, i, j]) ** 2 / denom, 0.0, 1.0)
    return result

