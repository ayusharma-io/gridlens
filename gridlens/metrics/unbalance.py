"""Three-phase voltage unbalance metrics."""

import cmath
import math
import sys


def voltage_unbalance_nema(va_rms: float, vb_rms: float, vc_rms: float) -> float:
    """Return the maximum absolute deviation from mean voltage as a ratio.

    Parameters
    ----------
    va_rms, vb_rms, vc_rms : float
        Three line-to-line RMS voltages (AB, BC, CA) in the same units.

    Returns
    -------
    float
        NEMA voltage unbalance. Multiply by 100 for percent.

    Raises
    ------
    ValueError
        If a magnitude is negative or non-finite, or all three are zero.
    """
    voltages = (va_rms, vb_rms, vc_rms)
    if not all(math.isfinite(v) and v >= 0 for v in voltages):
        raise ValueError("RMS voltages must be finite and nonnegative")
    scale = max(voltages)
    if scale == 0:
        raise ValueError("Mean voltage must be positive")

    # Scaling before summation keeps the mean finite for large inputs.
    scaled = [v / scale for v in voltages]
    mean = sum(scaled) / 3
    return float(max(abs(v - mean) for v in scaled) / mean)


def voltage_unbalance_vuf(va: complex, vb: complex, vc: complex) -> float:
    """Return the negative-to-positive sequence voltage magnitude ratio.

    Parameters
    ----------
    va, vb, vc : complex
        Fundamental voltage phasors in ABC order, with a common reference.
        For positive sequence, B lags A by 120 degrees and C leads by 120.

    Returns
    -------
    float
        Voltage unbalance factor, abs(V2) / abs(V1). Multiply by 100 for percent.

    Raises
    ------
    ValueError
        If a phasor is non-finite or the positive sequence is numerically zero.
    """
    phasors = (va, vb, vc)
    if not all(cmath.isfinite(v) for v in phasors):
        raise ValueError("Voltage phasors must be finite")
    scale = max(max(abs(v.real), abs(v.imag)) for v in phasors)
    if scale == 0:
        raise ValueError("Positive-sequence voltage must be nonzero")

    va, vb, vc = (v / scale for v in phasors)
    a = complex(-0.5, math.sqrt(3) / 2)
    # The common factor of 1/3 cancels in the ratio.
    positive = va + a * vb + a.conjugate() * vc
    negative = va + a.conjugate() * vb + a * vc
    # Allow for cancellation error in a pure negative or zero sequence.
    if abs(positive) <= 8 * sys.float_info.epsilon:
        raise ValueError("Positive-sequence voltage must be nonzero")
    return float(abs(negative) / abs(positive))
