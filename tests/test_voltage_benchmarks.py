"""Analytical recordings and IEEE 519 boundaries documented in docs/voltage-benchmarks.md."""

import math

import numpy as np
import pandas as pd
import pytest

from gridlens.analysis import compute_intervals
from gridlens.standards import check_ieee519_voltage
from gridlens.waveform import Waveform


@pytest.mark.parametrize("frequency", [50, 60])
@pytest.mark.parametrize("harmonic_rms", [0.0, 2.5, 2.50005])
def test_one_window_voltage_distortion(frequency, harmonic_rms):
    # One coherent 200 ms window, independent of the GridLens signal generator.
    t = np.arange(2400) / 12000
    angle = 2 * np.pi * frequency * t
    orders = (3, 5, 7, 9)
    voltage = math.sqrt(2) * (
        100 * np.sin(angle) + sum(harmonic_rms * np.sin(k * angle) for k in orders)
    )
    frame = compute_intervals(Waveform(t, voltage), f0=frequency)
    assert len(frame) == 1
    row = frame.iloc[0]
    expected_rms = math.sqrt(100**2 + 4 * harmonic_rms**2)
    assert row.urms == pytest.approx(expected_rms, abs=1e-10)
    assert row.freq == pytest.approx(frequency, abs=1e-10)
    for k in orders:
        assert row[f"h{k}"] == pytest.approx(harmonic_rms, abs=1e-10)
    assert row.thd == pytest.approx(2 * harmonic_rms, abs=1e-10)
    assert check_ieee519_voltage(frame, 11).passed == (harmonic_rms <= 2.5)


@pytest.mark.parametrize("frequency", [50, 60])
def test_one_sample_short_of_window(frequency):
    t = np.arange(2399) / 12000
    wave = Waveform(t, np.sin(2 * np.pi * frequency * t))
    frame = compute_intervals(wave, f0=frequency)
    assert frame.empty
    with pytest.raises(ValueError, match="too short"):
        check_ieee519_voltage(frame, 11)


@pytest.mark.parametrize(
    "bus_kv, individual, thd",
    [
        (1, 5, 8),
        (1.001, 3, 5),
        (69, 3, 5),
        (69.001, 1.5, 2.5),
        (161, 1.5, 2.5),
        (161.001, 1, 1.5),
    ],
)
def test_ieee519_voltage_class_boundaries(bus_kv, individual, thd):
    # With 21 sorted values the linear 95th percentile is the 20th.
    frame = pd.DataFrame({"h5": [individual] * 21, "thd": [thd] * 21}, dtype=float)
    assert check_ieee519_voltage(frame, bus_kv).passed
    for column, limit in (("h5", individual), ("thd", thd)):
        values = frame.copy()
        values.loc[0, column] = limit + 0.0001
        values.loc[1, column] = np.nextafter(float(limit), np.inf)
        assert check_ieee519_voltage(values, bus_kv).passed
        values.loc[1, column] = limit + 0.0001
        result = check_ieee519_voltage(values, bus_kv)
        assert not result.passed
        assert sum(not check.passed for check in result.checks) == 1


def test_ieee519_interpolated_percentile():
    # For 20 readings the 95th percentile is 5% of the gap from rank 19 to 20.
    frame = pd.DataFrame({"thd": [4.9] * 19 + [6.9]})
    assert check_ieee519_voltage(frame, 11).passed
    frame.loc[19, "thd"] = 6.902
    assert not check_ieee519_voltage(frame, 11).passed
