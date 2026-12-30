import numpy as np
import pytest

from variable_stars import eclipse_period, wave_period


@pytest.fixture
def nights():
    rng = np.random.default_rng(1)
    days = np.sort(rng.choice(2500, 200, replace=False))
    return 55500 + days + rng.normal(0, 0.05, 200), rng.normal(0, 0.02, 200)


@pytest.mark.parametrize("period", [2.7, 14.5, 60.0])
def test_wave_period(nights, period):
    t, noise = nights
    m = 13 + 0.2 * np.sin(2 * np.pi * t / period) + noise
    assert wave_period(t, m) == pytest.approx(period, rel=0.01)


def test_eclipse_period(nights):
    t, noise = nights
    phase = (t / 3.6) % 1
    m = 13 + 1.5 * (np.minimum(phase, 1 - phase) < 0.04) + noise
    assert eclipse_period(t, m) == pytest.approx(3.6, rel=0.001)
