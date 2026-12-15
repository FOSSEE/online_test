import unittest

try:
    import numpy
except ImportError:
    numpy = None

from yaksh.custom_assertion_message import (
    CustomAssertionError,
    check_almost_equal,
    check_equal,
)


class CheckEqualTests(unittest.TestCase):
    def test_matching_values_pass(self):
        self.assertIsNone(check_equal("[1, 2]", [1, 2], globals_={}))

    def test_mismatch_reports_expected_and_actual_values(self):
        with self.assertRaises(CustomAssertionError) as failure:
            check_equal("2", 3, globals_={})

        message = str(failure.exception)
        self.assertIn("Expected output: 3", message)
        self.assertIn("Your code returned: 2", message)

    def test_hidden_expected_value_is_omitted_and_hint_is_shown(self):
        with self.assertRaises(CustomAssertionError) as failure:
            check_equal("'submitted'", "expected sentinel", globals_={},
                        reveal_expected=False, hint="Check spelling.")

        message = str(failure.exception)
        self.assertNotIn("expected sentinel", message)
        self.assertIn("Your code returned: 'submitted'", message)
        self.assertIn("Hint: Check spelling.", message)

    def test_evaluation_error_is_reported(self):
        with self.assertRaises(CustomAssertionError) as failure:
            check_equal("missing_value", 3, globals_={})

        self.assertIn("NameError", str(failure.exception))
        self.assertIn("missing_value", str(failure.exception))


class CheckAlmostEqualTests(unittest.TestCase):
    def test_scalar_within_absolute_tolerance_passes(self):
        self.assertIsNone(check_almost_equal(
            "1.125", 1, tolerance=0.25, globals_={}
        ))

    def test_scalar_outside_tolerance_reports_the_mismatch(self):
        with self.assertRaises(CustomAssertionError) as failure:
            check_almost_equal("1.5", 1, tolerance=0.25, globals_={})

        message = str(failure.exception)
        self.assertIn("Expected output: 1 with tolerance", message)
        self.assertIn("0.25", message)
        self.assertIn("Your code returned: 1.5", message)

    @unittest.skipIf(numpy is None, "NumPy is not installed")
    def test_array_accepts_a_difference_within_relative_tolerance(self):
        scope = {"values": numpy.array([1.0, 11.0])}
        expected = numpy.array([1.0, 10.0])

        with self.assertRaises(CustomAssertionError):
            check_almost_equal("values", expected, tolerance=0, rtol=0,
                               globals_=scope)
        self.assertIsNone(check_almost_equal(
            "values", expected, tolerance=0, rtol=0.11, globals_=scope
        ))
