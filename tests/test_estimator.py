import unittest

from estimator import (
    Estimate,
    Improvement,
    estimate_after_improvements,
    estimate_compensation,
    recommend_improvements,
)


class EstimatorTests(unittest.TestCase):
    def test_estimate_returns_range_around_midpoint(self):
        estimate = estimate_compensation(
            "Software engineering", 4, "Other Indian city", set(), set()
        )

        self.assertAlmostEqual(estimate.low, estimate.midpoint * 0.8)
        self.assertAlmostEqual(estimate.high, estimate.midpoint * 1.2)

    def test_relevant_profile_signals_raise_estimate(self):
        baseline = estimate_compensation(
            "Data and analytics", 4, "Other Indian city", set(), set()
        )
        stronger_profile = estimate_compensation(
            "Data and analytics",
            4,
            "Bengaluru",
            {"SQL", "Python", "Statistics"},
            {"portfolio", "metrics"},
        )

        self.assertGreater(stronger_profile.midpoint, baseline.midpoint)

    def test_non_it_career_families_can_be_estimated(self):
        healthcare = estimate_compensation(
            "Healthcare", 4, "Other Indian city", {"Patient care"}, set()
        )
        education = estimate_compensation(
            "Education and training", 4, "Other Indian city", set(), set()
        )

        self.assertGreater(healthcare.midpoint, 0)
        self.assertGreater(education.midpoint, 0)
        self.assertNotEqual(healthcare.midpoint, education.midpoint)

    def test_negative_experience_is_rejected(self):
        with self.assertRaises(ValueError):
            estimate_compensation("Software engineering", -1, "Mumbai", set(), set())

    def test_recommendations_create_a_bounded_improvement_scenario(self):
        current = Estimate(low=8.0, midpoint=10.0, high=12.0)
        recommendations = recommend_improvements("Software engineering", set(), set())
        projected, uplift = estimate_after_improvements(current, recommendations)

        self.assertGreater(projected.midpoint, current.midpoint)
        self.assertLessEqual(uplift, 0.25)
        self.assertAlmostEqual(projected.low, projected.midpoint * 0.8)

    def test_improvement_scenario_caps_large_uplifts(self):
        current = Estimate(low=8.0, midpoint=10.0, high=12.0)
        recommendations = [Improvement("Large", "Test only", 0.5)]

        projected, uplift = estimate_after_improvements(current, recommendations)

        self.assertEqual(uplift, 0.25)
        self.assertEqual(projected.midpoint, 12.5)


if __name__ == "__main__":
    unittest.main()
