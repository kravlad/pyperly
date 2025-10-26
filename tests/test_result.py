import pytest

from pyperly.result import Result


class TestResult:
    """Tests for Result class."""

    def test_new_ok_creates_success_result(self):
        """Test that new_ok creates a successful result."""
        result = Result.new_ok(42)
        assert result.ok is True
        assert result.value == 42
        assert result.error is None

    def test_new_error_creates_error_result(self):
        """Test that new_error creates an error result."""
        exc = ValueError("test error")
        result = Result.new_error(exc)
        assert result.ok is False
        assert result.value is None
        assert result.error is exc

    def test_new_ok_with_none_value(self):
        """Test that new_ok can wrap None as a valid value."""
        result = Result.new_ok(None)
        assert result.ok is True
        assert result.value is None
        assert result.error is None

    def test_new_ok_with_complex_types(self):
        """Test new_ok with complex types."""
        data = {"key": "value", "nested": [1, 2, 3]}
        result = Result.new_ok(data)
        assert result.ok is True
        assert result.value == data
        assert result.value is data  # Same reference

    def test_new_error_preserves_exception_type(self):
        """Test that new_error preserves the original exception type."""
        exceptions = [
            ValueError("value error"),
            TypeError("type error"),
            RuntimeError("runtime error"),
            KeyError("key error"),
        ]

        for exc in exceptions:
            result = Result.new_error(exc)
            assert result.error is exc
            assert type(result.error) is type(exc)
            assert str(result.error) == str(exc)

    def test_result_is_frozen(self):
        """Test that Result instances are immutable (frozen)."""
        result = Result.new_ok(42)

        with pytest.raises(AttributeError):
            result.ok = False

        with pytest.raises(AttributeError):
            result.value = 100

    def test_multiple_results_are_independent(self):
        """Test that multiple Result instances don't interfere with each other."""
        result1 = Result.new_ok(10)
        result2 = Result.new_error(ValueError("error"))
        result3 = Result.new_ok(20)

        assert result1.ok is True
        assert result2.ok is False
        assert result3.ok is True
        assert result1.value == 10
        assert result3.value == 20
        assert result2.error is not None

    def test_result_with_callable_value(self):
        """Test Result can wrap callable objects."""

        def my_func():
            return "hello"

        result = Result.new_ok(my_func)
        assert result.ok is True
        assert callable(result.value)
        assert result.value() == "hello"

    def test_exception_with_traceback_preserved(self):
        """Test that exception with traceback is preserved in Result."""
        try:
            raise ValueError("original error")
        except ValueError as e:
            result = Result.new_error(e)

        assert result.error is not None
        assert isinstance(result.error, ValueError)
        assert result.error.__traceback__ is not None
