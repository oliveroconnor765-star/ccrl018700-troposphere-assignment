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

    def test_valid_falsy_string_default(self):
        """An empty string is a valid String default."""
        Parameter("Foo", Type="String", Default="").validate()

    def test_valid_falsy_number_default(self):
        """Zero (int or float) is a valid Number default."""
        Parameter("Foo", Type="Number", Default=0).validate()
        Parameter("Foo", Type="Number", Default=0.0).validate()

    def test_valid_falsy_list_number_default(self):
        """A comma-separated string containing only zeros is valid."""
        Parameter("Foo", Type="List<Number>", Default="0").validate()
        Parameter("Foo", Type="List<Number>", Default="0,0,0").validate()

    def test_invalid_falsy_string_default_wrong_type(self):
        """A non-string falsy value must be rejected for a String parameter."""
        with self.assertRaises(ValueError):
            Parameter("Foo", Type="String", Default=0).validate()
        with self.assertRaises(ValueError):
            Parameter("Foo", Type="String", Default=0.0).validate()

    def test_invalid_falsy_number_default_empty_string(self):
        """An empty string cannot be coerced to a number and must be rejected."""
        with self.assertRaises(ValueError):
            Parameter("Foo", Type="Number", Default="").validate()

    def test_invalid_falsy_list_number_default_empty_string(self):
        """An empty string is not a valid List<Number> default."""
        with self.assertRaises(ValueError):
            Parameter("Foo", Type="List<Number>", Default="").validate()

    def test_no_default_still_valid(self):
        """Omitting Default entirely must continue to pass validation."""
        Parameter("Foo", Type="String").validate()
        Parameter("Foo", Type="Number").validate()
        Parameter("Foo", Type="List<Number>").validate()
        Parameter("Foo", Type="CommaDelimitedList").validate()


if __name__ == "__main__":
    unittest.main()
