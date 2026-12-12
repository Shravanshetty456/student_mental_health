import unittest

from fastapi import HTTPException

from main import build_wellness_report


def build_report(initial_score, emotions):
    results = [{"emotion": emotion} for emotion in emotions]
    return build_wellness_report(initial_score, results)


class WellnessScoringTests(unittest.TestCase):

    def test_positive_and_neutral_patterns_do_not_increase_score(self):
        report = build_report(
            7.5,
            ["joy", "love", "surprise", "joy", "love"]
        )

        self.assertEqual(report["emotional_penalty"], 0)
        self.assertEqual(report["final_wellness_score"], 7.5)

    def test_negative_pattern_reduces_score_by_mean_valence(self):
        report = build_report(
            7.5,
            ["sadness", "fear", "anger", "sadness", "fear"]
        )

        self.assertEqual(report["emotional_penalty"], 1.8)
        self.assertEqual(report["final_wellness_score"], 5.7)

    def test_penalty_is_capped_and_final_score_is_clamped(self):
        capped = build_report(9.0, ["sadness"] * 5)
        clamped = build_report(1.0, ["fear"] * 5)

        self.assertEqual(capped["emotional_penalty"], 2.0)
        self.assertEqual(capped["final_wellness_score"], 7.0)
        self.assertEqual(clamped["final_wellness_score"], 0.0)

    def test_unknown_emotion_label_is_reported(self):
        with self.assertRaises(HTTPException) as error:
            build_report(7.5, ["unknown"] * 5)

        self.assertEqual(error.exception.status_code, 500)


if __name__ == "__main__":
    unittest.main()
