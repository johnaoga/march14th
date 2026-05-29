import unittest

from pi_digit_lab import PiDigitExplorer


class PipelineTest(unittest.TestCase):
    def test_builtin_pipeline_runs(self):
        explorer = PiDigitExplorer()
        data = explorer.data.load_text("3.1415926535")
        processed = explorer.preprocessing.apply(
            data,
            [
                "drop_leading_integer",
                ("limit_digits", {"max_digits": 10}),
            ],
        )
        result = explorer.methods.run("digit_frequency", processed)

        self.assertEqual(processed.digits, "1415926535")
        self.assertEqual(result.metrics["digits"], 10)
        self.assertIn("bar_chart", result.visualizations)
