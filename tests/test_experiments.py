import numpy as np
import pandas as pd
import pytest

from marketmaking.experiments import (NAIVE_LIMIT, best_limit, crossing, matched_half_spread,
                                      tolerance, unwinding_time)


def test_crossing_by_hand():
    assert crossing([0, 1, 2], [4, 2, -2]) == pytest.approx(1.5)
    assert np.isnan(crossing([0, 1], [2, 1]))


def test_tolerance_by_hand():
    # Score 10 at 1 and 8 at factors 1/2 and 2: 9 is crossed half way in log scale.
    t = pd.DataFrame({"s": [8.0, 10.0, 8.0], "aware": 10.0}, index=[0.5, 1.0, 2.0])
    assert tolerance(t, "s") == pytest.approx((2**-0.5, 2**0.5))


def test_constants_of_the_project():
    # Average of 0.5*0.4*(1 - t) plus 10 log(1 + 1/15): 0.1 + 0.6454, and the time step
    assert matched_half_spread() == pytest.approx(0.7455, abs=2e-4)
    assert unwinding_time() == pytest.approx(0.1293, abs=1e-4)
    assert best_limit(range(4, 9)).idxmax() == NAIVE_LIMIT
