import cmath
import math

import pytest

from gridlens.metrics import voltage_unbalance_nema, voltage_unbalance_vuf


def test_nema_balanced():
    assert voltage_unbalance_nema(400, 400, 400) == 0


def test_nema_largest_deviation_below_mean():
    # Mean 400 V, maximum absolute deviation 20 V.
    assert voltage_unbalance_nema(405, 380, 415) == pytest.approx(0.05)


def test_nema_missing_line_and_scale():
    assert voltage_unbalance_nema(0, 400, 400) == pytest.approx(1)
    assert voltage_unbalance_nema(1e308, 1e308, 1e308) == 0


@pytest.mark.parametrize(
    "values", [(0, 0, 0), (1, -1, 1), (1, math.inf, 1), (1, 1, math.nan)]
)
def test_nema_invalid(values):
    with pytest.raises(ValueError):
        voltage_unbalance_nema(*values)


def test_vuf_balanced_abc():
    a = cmath.exp(2j * math.pi / 3)
    assert voltage_unbalance_vuf(1, a**2, a) == pytest.approx(0, abs=1e-14)


@pytest.mark.parametrize("scale", [1, 1e-15, 230j, 1e200])
def test_vuf_known_sequence_components(scale):
    # Positive sequence 100, negative sequence 5, common offset 7.
    a = cmath.exp(2j * math.pi / 3)
    va = 100 + 5 + 7
    vb = 100 * a**2 + 5 * a + 7
    vc = 100 * a + 5 * a**2 + 7
    result = voltage_unbalance_vuf(scale * va, scale * vb, scale * vc)
    assert result == pytest.approx(0.05)


def test_vuf_detects_angle_unbalance_with_equal_magnitudes():
    assert voltage_unbalance_vuf(1, -1, -1) == pytest.approx(1)


def test_vuf_pure_negative_sequence():
    a = cmath.exp(2j * math.pi / 3)
    with pytest.raises(ValueError):
        voltage_unbalance_vuf(1, a, a**2)


@pytest.mark.parametrize(
    "values", [(0, 0, 0), (1, 1, 1), (1, math.inf, 1), (1, 1, complex(0, math.nan))]
)
def test_vuf_invalid(values):
    with pytest.raises(ValueError):
        voltage_unbalance_vuf(*values)
