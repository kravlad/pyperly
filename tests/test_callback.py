import pytest

from pyperly.callback import Callback, CallbackResult, CallbackType


class TestCallbackResult:
    """Tests for CallbackResult class."""

    def test_unwrap_with_value(self):
        """Test unwrap returns the value when present."""
        result = CallbackResult(fn_type=CallbackType.BIND, value=42)
        assert result.unwrap() == 42

    def test_unwrap_with_none_and_default(self):
        """Test unwrap returns default when value is None."""
        result = CallbackResult(fn_type=CallbackType.BIND, value=None, default=100)
        assert result.unwrap() == 100

    def test_unwrap_with_none_and_no_default(self):
        """Test unwrap returns None when no default."""
        result = CallbackResult(fn_type=CallbackType.BIND, value=None)
        assert result.unwrap() is None

    def test_has_default_true(self):
        """Test has_default property when default is set."""
        result = CallbackResult(fn_type=CallbackType.BIND, value=None, default=0)
        assert result.has_default is True

    def test_has_default_false(self):
        """Test has_default property when default is None."""
        result = CallbackResult(fn_type=CallbackType.BIND, value=42)
        assert result.has_default is False

    def test_is_none_true(self):
        """Test is_none property when both value and default are None."""
        result = CallbackResult(fn_type=CallbackType.BIND, value=None)
        assert result.is_none is True

    def test_is_none_false_with_value(self):
        """Test is_none property when value is present."""
        result = CallbackResult(fn_type=CallbackType.BIND, value=42)
        assert result.is_none is False

    def test_is_none_false_with_default(self):
        """Test is_none property when default is present."""
        result = CallbackResult(fn_type=CallbackType.BIND, value=None, default=10)
        assert result.is_none is False

    def test_bool_truthy_value(self):
        """Test __bool__ with truthy value."""
        result = CallbackResult(fn_type=CallbackType.BIND, value=42)
        assert bool(result) is True

    def test_bool_falsy_value(self):
        """Test __bool__ with falsy value."""
        result = CallbackResult(fn_type=CallbackType.BIND, value=0)
        assert bool(result) is False

    def test_bool_none_value(self):
        """Test __bool__ with None value."""
        result = CallbackResult(fn_type=CallbackType.BIND, value=None)
        assert bool(result) is False

    def test_bool_with_default(self):
        """Test __bool__ considers value, not default."""
        result = CallbackResult(fn_type=CallbackType.BIND, value=None, default=42)
        assert bool(result) is False

    def test_repr(self):
        """Test __repr__ output."""
        result = CallbackResult(fn_type=CallbackType.BIND, value=42, allow_none=True, default=10)
        repr_str = repr(result)
        assert "CallbackResult" in repr_str
        assert "BIND" in repr_str
        assert "42" in repr_str
        assert "True" in repr_str
        assert "10" in repr_str

    @pytest.mark.asyncio
    async def test_await(self):
        """Test that CallbackResult is awaitable."""
        result = CallbackResult(fn_type=CallbackType.BIND, value=42)
        awaited_result = await result
        assert awaited_result is result
        assert awaited_result.value == 42


class TestCallback:
    """Tests for Callback class."""

    def test_update_args_with_result_no_result_kw(self):
        """Test update_args_with_result prepends result to args."""

        def fn(x: int) -> int:
            return x * 2

        callback = Callback(fn_type=CallbackType.BIND, fn=fn, args=(10,), kwargs={}, is_async=False)
        callback.update_args_with_result(5)
        assert callback.args == (5, 10)

    def test_update_args_with_result_with_result_kw(self):
        """Test update_args_with_result adds result to kwargs."""

        def fn(x: int, result: int) -> int:
            return x + result

        callback = Callback(
            fn_type=CallbackType.BIND,
            fn=fn,
            args=(10,),
            kwargs={},
            is_async=False,
            result_kw="result",
        )
        callback.update_args_with_result(5)
        assert callback.args == (10,)
        assert callback.kwargs == {"result": 5}

    def test_sync_call_bind_type(self):
        """Test sync_call for BIND callback."""

        def multiply(x: int) -> int:
            return x * 2

        callback = Callback(
            fn_type=CallbackType.BIND, fn=multiply, args=(5,), kwargs={}, is_async=False
        )
        result = callback.sync_call()
        assert isinstance(result, CallbackResult)
        assert result.fn_type == CallbackType.BIND
        assert result.value == 10

    def test_sync_call_apply_type(self):
        """Test sync_call for APPLY callback."""
        side_effect = []

        def log_value(x: int) -> None:
            side_effect.append(x)

        callback = Callback(
            fn_type=CallbackType.APPLY, fn=log_value, args=(42,), kwargs={}, is_async=False
        )
        result = callback.sync_call()
        assert result.fn_type == CallbackType.APPLY
        assert side_effect == [42]

    def test_sync_call_ensure_type(self):
        """Test sync_call for ENSURE callback."""

        def is_positive(x: int) -> bool:
            return x > 0

        callback = Callback(
            fn_type=CallbackType.ENSURE, fn=is_positive, args=(5,), kwargs={}, is_async=False
        )
        result = callback.sync_call()
        assert result.fn_type == CallbackType.ENSURE
        assert result.value is True

    def test_sync_call_with_default(self):
        """Test sync_call with default value."""

        def return_none(x: int) -> None:
            return None

        callback = Callback(
            fn_type=CallbackType.BIND,
            fn=return_none,
            args=(5,),
            kwargs={},
            is_async=False,
            default=42,
        )
        result = callback.sync_call()
        assert result.value is None
        assert result.default == 42

    @pytest.mark.asyncio
    async def test_async_call_bind_type(self):
        """Test async_call for BIND callback."""

        async def async_multiply(x: int) -> int:
            return x * 2

        callback = Callback(
            fn_type=CallbackType.BIND, fn=async_multiply, args=(5,), kwargs={}, is_async=True
        )
        result = await callback.async_call()
        assert isinstance(result, CallbackResult)
        assert result.fn_type == CallbackType.BIND
        assert result.value == 10

    @pytest.mark.asyncio
    async def test_async_call_apply_type(self):
        """Test async_call for APPLY callback."""
        side_effect = []

        async def async_log(x: int) -> None:
            side_effect.append(x)

        callback = Callback(
            fn_type=CallbackType.APPLY, fn=async_log, args=(42,), kwargs={}, is_async=True
        )
        result = await callback.async_call()
        assert result.fn_type == CallbackType.APPLY
        assert side_effect == [42]

    @pytest.mark.asyncio
    async def test_async_call_ensure_type(self):
        """Test async_call for ENSURE callback."""

        async def async_is_positive(x: int) -> bool:
            return x > 0

        callback = Callback(
            fn_type=CallbackType.ENSURE, fn=async_is_positive, args=(5,), kwargs={}, is_async=True
        )
        result = await callback.async_call()
        assert result.fn_type == CallbackType.ENSURE
        assert result.value is True

    def test_call_sync(self):
        """Test __call__ dispatches to sync_call."""

        def add(x: int, y: int) -> int:
            return x + y

        callback = Callback(
            fn_type=CallbackType.BIND, fn=add, args=(3, 4), kwargs={}, is_async=False
        )
        result = callback()
        assert isinstance(result, CallbackResult)
        assert result.value == 7

    @pytest.mark.asyncio
    async def test_call_async(self):
        """Test __call__ dispatches to async_call."""

        async def async_add(x: int, y: int) -> int:
            return x + y

        callback = Callback(
            fn_type=CallbackType.BIND, fn=async_add, args=(3, 4), kwargs={}, is_async=True
        )
        result = await callback()
        assert isinstance(result, CallbackResult)
        assert result.value == 7

    def test_repr(self):
        """Test __repr__ output."""

        def test_fn(x: int) -> int:
            return x

        callback = Callback(
            fn_type=CallbackType.BIND,
            fn=test_fn,
            args=(5,),
            kwargs={"y": 10},
            is_async=False,
            result_kw="result",
            allow_none=True,
            default=42,
        )
        repr_str = repr(callback)
        assert "Callback" in repr_str
        assert "BIND" in repr_str
        assert "test_fn" in repr_str
        assert "(5,)" in repr_str
        assert "{'y': 10}" in repr_str
        assert "False" in repr_str
        assert "result" in repr_str


class TestCallbackIntegration:
    """Integration tests for Callback functionality."""

    def test_callback_with_complex_args(self):
        """Test callback with multiple args and kwargs."""

        def complex_fn(a: int, b: int, c: int = 0, d: int = 0) -> int:
            return a + b + c + d

        callback = Callback(
            fn_type=CallbackType.BIND,
            fn=complex_fn,
            args=(1, 2),
            kwargs={"c": 3, "d": 4},
            is_async=False,
        )
        result = callback.sync_call()
        assert result.value == 10

    def test_callback_chaining_result(self):
        """Test that callback result can be used for chaining."""

        def double(x: int) -> int:
            return x * 2

        callback1 = Callback(
            fn_type=CallbackType.BIND, fn=double, args=(5,), kwargs={}, is_async=False
        )
        result1 = callback1.sync_call()

        callback2 = Callback(
            fn_type=CallbackType.BIND, fn=double, args=(), kwargs={}, is_async=False
        )
        callback2.update_args_with_result(result1.value)
        result2 = callback2.sync_call()

        assert result2.value == 20

    @pytest.mark.asyncio
    async def test_mixed_sync_async_results(self):
        """Test that sync and async callbacks produce compatible results."""

        def sync_fn(x: int) -> int:
            return x * 2

        async def async_fn(x: int) -> int:
            return x * 2

        sync_callback = Callback(
            fn_type=CallbackType.BIND, fn=sync_fn, args=(5,), kwargs={}, is_async=False
        )
        async_callback = Callback(
            fn_type=CallbackType.BIND, fn=async_fn, args=(5,), kwargs={}, is_async=True
        )

        sync_result = sync_callback.sync_call()
        async_result = await async_callback.async_call()

        assert sync_result.value == async_result.value
        assert type(sync_result) is type(async_result)

    def test_callback_with_none_result(self):
        """Test callback handling None results."""

        def return_none(x: int) -> None:
            return None

        callback = Callback(
            fn_type=CallbackType.BIND,
            fn=return_none,
            args=(5,),
            kwargs={},
            is_async=False,
            allow_none=False,
        )
        result = callback.sync_call()
        assert result.value is None
        assert result.allow_none is False

    def test_callback_ensure_with_false_result(self):
        """Test ENSURE callback with False result."""

        def is_even(x: int) -> bool:
            return x % 2 == 0

        callback = Callback(
            fn_type=CallbackType.ENSURE, fn=is_even, args=(5,), kwargs={}, is_async=False, default=0
        )
        result = callback.sync_call()
        assert result.value is False
        assert result.default == 0
        assert bool(result) is False
