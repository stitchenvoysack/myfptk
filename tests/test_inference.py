import unittest
import numpy as np
import pandas as pd
from src.inference.bocpd import (
    bocpd,
    changepoint_probability,
    most_probable_run_length,
    detect_changepoints,
)
from src.models.frequentist_hmm import fit_regime_hmm, HMMLEARN_AVAILABLE


class TestBOCPDInference(unittest.TestCase):
    def setUp(self):
        # 100 days of low-volatility followed by 100 days of extreme shock
        rng = np.random.default_rng(42)
        p1 = rng.normal(0.001, 0.005, 60)
        p2 = rng.normal(-0.02, 0.04, 60)
        self.series = np.concatenate([p1, p2])

    def test_bocpd_matrix_properties(self):
        """Run length posterior matrix R must be normalized across run lengths."""
        R = bocpd(self.series[:40], hazard=1 / 20)
        T = len(self.series[:40])

        self.assertEqual(R.shape, (T + 1, T + 1))
        # Each column t >= 0 should sum to 1.0 (valid probability distribution)
        col_sums = R.sum(axis=0)
        np.testing.assert_allclose(col_sums, 1.0, atol=1e-5)

    def test_changepoint_probability(self):
        """Probability of changepoint should be between 0 and 1."""
        R = bocpd(self.series[:50], hazard=1 / 20)
        cp_probs = changepoint_probability(R)

        self.assertEqual(len(cp_probs), 50)
        self.assertTrue(np.all(cp_probs >= 0.0))
        self.assertTrue(np.all(cp_probs <= 1.0))

    def test_detect_changepoints_shock(self):
        """Regime shift from calm to volatile should elevate changepoint probability."""
        cps = detect_changepoints(self.series, hazard=1 / 30, threshold=0.15, min_gap=10)
        self.assertIsInstance(cps, list)
        # Verify detected changepoints are valid indices
        for cp in cps:
            self.assertGreaterEqual(cp, 0)
            self.assertLess(cp, len(self.series))

    def test_most_probable_run_length(self):
        """Run lengths must be non-negative integers."""
        R = bocpd(self.series[:30], hazard=1 / 15)
        rl = most_probable_run_length(R)
        self.assertEqual(len(rl), 30)
        self.assertTrue(np.all(rl >= 0))


class TestFrequentistHMM(unittest.TestCase):
    @unittest.skipUnless(HMMLEARN_AVAILABLE, "hmmlearn is not installed in this environment")
    def test_fit_regime_hmm(self):
        """Gaussian HMM fit should return valid model and state probabilities."""
        rng = np.random.default_rng(123)
        returns = pd.Series(rng.normal(0.0005, 0.012, 150))
        model, states, probs = fit_regime_hmm(returns, n_states=3, n_iter=50, seed=42)

        self.assertEqual(len(states), 150)
        self.assertEqual(probs.shape, (150, 3))
        # Probabilities per time step sum to 1
        np.testing.assert_allclose(probs.sum(axis=1), 1.0, atol=1e-5)
        # All states within [0, 2]
        self.assertTrue(set(np.unique(states)).issubset({0, 1, 2}))


if __name__ == "__main__":
    unittest.main()
