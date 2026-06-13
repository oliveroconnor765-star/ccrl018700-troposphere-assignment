import unittest

from troposphere import Parameter, Ref


class TestInitArguments(unittest.TestCase):
    def test_title_max_length(self):
        title = "i" * 256
        with self.assertRaises(ValueError):
            Parameter(title, Type="String")

    def test_ref_can_be_requested(self):
        param = Parameter("title", Type="String")
        reference = param.ref()

        self.assertIsInstance(reference, Ref)
        self.assertDictEqual(reference.data, {"Ref": "title"})


class TestParameterValidator(unittest.TestCase):
    def test_allowed_pattern_for_number(self):
        with self.assertRaises(ValueError):
            Parameter("Foo", Type="Number", AllowedPattern="^[a-zA-Z0-9]*$").validate()

    def test_allowed_pattern_for_comma_delimited_list_and_string(self):
        Parameter(
            "Foo",
            Type="CommaDelimitedList",
            AllowedPattern="^[A-Z]{2}$",
            Default="",
        ).validate()

        Parameter(
            "Foo",
            Type="String",
            AllowedPattern="^[A-Z]{2}$",
            Default="",
        ).validate()

    def test_aws_specific_type(self):
        Parameter(
            "Foo",
            Type="AWS::EC2::KeyPair::KeyName",
            Default="",
        ).validate()

    def test_valid_falsy_defaults_are_accepted(self):
        # Falsy defaults that are valid for their declared Type must still
        # pass validation. Regression: these previously skipped the default
        # type check entirely because the guard tested truthiness.
        Parameter("Foo", Type="String", Default="").validate()
        Parameter("Foo", Type="Number", Default=0).validate()
        Parameter("Foo", Type="Number", Default=0.0).validate()
        # A List<Number> default whose elements include a zero is valid too.
        Parameter("Foo", Type="List<Number>", Default="0,1").validate()

    def test_invalid_falsy_default_string(self):
        # A falsy, non-string default must be rejected for a String parameter,
        # exactly as a truthy non-string default (e.g. Default=5) already is.
        with self.assertRaises(ValueError):
            Parameter("Foo", Type="String", Default=0).validate()

    def test_invalid_falsy_default_number(self):
        # An empty string cannot be coerced to a number and must be rejected.
        with self.assertRaises(ValueError):
            Parameter("Foo", Type="Number", Default="").validate()

    def test_invalid_falsy_default_list_number(self):
        # An empty string is not a valid List<Number> and must be rejected.
        with self.assertRaises(ValueError):
            Parameter("Foo", Type="List<Number>", Default="").validate()


if __name__ == "__main__":
    unittest.main()
