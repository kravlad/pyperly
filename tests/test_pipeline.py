import pytest

from pyperly.pipeline import Pipeline, abind, alet, apply, bind, ensure, let
from pyperly.result import Result


class TestPipelineBasics:
    """Basic pipeline creation and execution tests."""

    def test_pipeline_empty_run(self):
        """Test empty pipeline returns None."""
        result = Pipeline().run()
        assert result is None

    def test_pipeline_with_initial_value(self):
        """Test pipeline with initial value."""
        result = Pipeline(42).run()
        assert result == 42

    def test_let_with_value(self):
        """Test let() with direct value."""
        result = let(10).run()
        assert result == 10

    def test_let_with_callable(self):
        """Test let() with callable."""
        result = let(lambda: 100).run()
        assert result == 100

    def test_let_with_callable_and_args(self):
        """Test let() with callable and arguments."""
        result = let(lambda x, y: x + y, 5, 10).run()
        assert result == 15

    def test_let_with_kwargs(self):
        """Test let() with keyword arguments."""
        result = let(lambda x, y: x * y, x=3, y=4).run()
        assert result == 12

    def test_let_with_allow_none(self):
        """Test let() with allow_none parameter."""
        result = let(lambda: None, allow_none=True).bind(lambda x: 42).run()
        assert result == 42

    def test_let_with_default(self):
        """Test let() with default parameter."""
        result = let(lambda: None, default=100).run()
        assert result == 100

    def test_let_with_args_and_kwargs(self):
        """Test let() with both positional and keyword arguments."""
        result = let(lambda a, b, c, d: a + b + c + d, 1, 2, c=3, d=4).run()
        assert result == 10

    @pytest.mark.asyncio
    async def test_alet_with_async_callable(self):
        """Test alet() with async callable."""

        async def get_value():
            return 42

        result = await alet(get_value).arun()
        assert result == 42

    @pytest.mark.asyncio
    async def test_alet_with_args(self):
        """Test alet() with arguments."""

        async def add(x, y):
            return x + y

        result = await alet(add, 10, 20).arun()
        assert result == 30

    @pytest.mark.asyncio
    async def test_alet_with_allow_none(self):
        """Test alet() with allow_none parameter."""

        async def return_none():
            return None

        result = await alet(return_none, allow_none=True).bind(lambda x: 50).arun()
        assert result == 50

    @pytest.mark.asyncio
    async def test_alet_with_default(self):
        """Test alet() with default parameter."""

        async def return_none():
            return None

        result = await alet(return_none, default=200).arun()
        assert result == 200

    @pytest.mark.asyncio
    async def test_alet_with_args_and_kwargs(self):
        """Test alet() with both positional and keyword arguments."""

        async def calc(a, b, c, d):
            return a + b + c + d

        result = await alet(calc, 10, 20, c=30, d=40).arun()
        assert result == 100


class TestBind:
    """Tests for bind operations."""

    def test_bind_simple(self):
        """Test simple bind transformation."""
        result = let(5).bind(lambda x: x * 2).run()
        assert result == 10

    def test_bind_chain(self):
        """Test chained bind operations."""
        result = let(5).bind(lambda x: x * 2).bind(lambda x: x + 3).run()
        assert result == 13

    def test_bind_with_args(self):
        """Test bind with additional arguments."""
        result = let(5).bind(lambda x, y: x + y, 10).run()
        assert result == 15

    def test_bind_with_kwargs(self):
        """Test bind with keyword arguments."""
        result = let(5).bind(lambda x, y, z: x + y + z, y=10, z=20).run()
        assert result == 35

    def test_bind_with_result_kw(self):
        """Test bind with result_kw parameter."""
        result = let(5).bind(lambda a, b: b - a, result_kw="b", a=10).run()
        assert result == -5

    def test_bind_with_args_and_kwargs(self):
        """Test bind with both positional and keyword arguments."""
        result = let(5).bind(lambda x, a, b, c: x + a + b + c, 10, b=20, c=30).run()
        assert result == 65

    def test_bind_with_args_kwargs_and_result_kw(self):
        """Test bind with args, kwargs, and result_kw together."""
        result = (
            let(5).bind(lambda a, b, val, c: a + b + val + c, 10, result_kw="val", b=20, c=30).run()
        )
        assert result == 65

    def test_bind_returns_none(self):
        """Test bind that returns None stops pipeline."""
        result = let(5).bind(lambda x: None).bind(lambda x: x * 2).run()
        assert result is None

    def test_bind_with_allow_none_true(self):
        """Test bind with allow_none=True continues on None."""
        result = let(5).bind(lambda x: None, allow_none=True).bind(lambda x: 10).run()
        assert result == 10

    def test_bind_with_default(self):
        """Test bind with default value."""
        result = let(5).bind(lambda x: None, default=100).run()
        assert result == 100

    @pytest.mark.asyncio
    async def test_abind_simple(self):
        """Test simple async bind."""

        async def double(x):
            return x * 2

        result = await let(5).abind(double).arun()
        assert result == 10

    @pytest.mark.asyncio
    async def test_abind_with_args(self):
        """Test abind with arguments."""

        async def add(x, y, z):
            return x + y + z

        result = await let(5).abind(add, 10, 15).arun()
        assert result == 30

    @pytest.mark.asyncio
    async def test_abind_with_result_kw(self):
        """Test abind with result_kw."""

        async def multiply(a, value):
            return a * value

        result = await let(5).abind(multiply, result_kw="value", a=3).arun()
        assert result == 15

    @pytest.mark.asyncio
    async def test_abind_with_args_and_kwargs(self):
        """Test abind with both positional and keyword arguments."""

        async def calc(x, a, b, c):
            return x + a + b + c

        result = await let(5).abind(calc, 10, b=15, c=20).arun()
        assert result == 50

    @pytest.mark.asyncio
    async def test_abind_with_args_kwargs_and_result_kw(self):
        """Test abind with args, kwargs, and result_kw together."""

        async def calc(a, val, b, c):
            return a + val + b + c

        result = await let(5).abind(calc, 10, result_kw="val", b=20, c=30).arun()
        assert result == 65


class TestApply:
    """Tests for apply operations."""

    def test_apply_side_effect(self):
        """Test apply for side effects."""
        side_effects = []
        result = let(5).apply(lambda x: side_effects.append(x)).bind(lambda x: x * 2).run()
        assert result == 10
        assert side_effects == [5]

    def test_apply_preserves_value(self):
        """Test apply doesn't change pipeline value."""
        result = let(42).apply(lambda x: 999).run()
        assert result == 42

    def test_apply_with_args(self):
        """Test apply with additional arguments."""
        log = []
        result = let(5).apply(lambda x, msg: log.append(f"{msg}: {x}"), "value").run()
        assert result == 5
        assert log == ["value: 5"]

    def test_apply_with_result_kw(self):
        """Test apply with result_kw."""
        log = []
        result = (
            let(10)
            .apply(lambda prefix, val: log.append(f"{prefix}{val}"), result_kw="val", prefix="num=")
            .run()
        )
        assert result == 10
        assert log == ["num=10"]

    def test_apply_with_args_and_kwargs(self):
        """Test apply with both positional and keyword arguments."""
        log = []
        result = let(5).apply(lambda x, a, b, c: log.append(x + a + b + c), 10, b=20, c=30).run()
        assert result == 5
        assert log == [65]

    def test_apply_with_args_kwargs_and_result_kw(self):
        """Test apply with args, kwargs, and result_kw together."""
        log = []
        result = (
            let(5)
            .apply(lambda a, val, b: log.append(f"{a}-{val}-{b}"), 10, result_kw="val", b=20)
            .run()
        )
        assert result == 5
        assert log == ["10-5-20"]

    @pytest.mark.asyncio
    async def test_aapply_side_effect(self):
        """Test async apply for side effects."""
        log = []

        async def async_log(x):
            log.append(x)

        result = await let(42).aapply(async_log).arun()
        assert result == 42
        assert log == [42]

    @pytest.mark.asyncio
    async def test_aapply_with_args(self):
        """Test aapply with arguments."""
        log = []

        async def async_log(x, prefix):
            log.append(f"{prefix}{x}")

        result = await let(5).aapply(async_log, "val:").arun()
        assert result == 5
        assert log == ["val:5"]

    @pytest.mark.asyncio
    async def test_aapply_with_args_and_kwargs(self):
        """Test aapply with both positional and keyword arguments."""
        log = []

        async def async_log(x, a, b, c):
            log.append(x + a + b + c)

        result = await let(5).aapply(async_log, 10, b=20, c=30).arun()
        assert result == 5
        assert log == [65]

    @pytest.mark.asyncio
    async def test_aapply_with_args_kwargs_and_result_kw(self):
        """Test aapply with args, kwargs, and result_kw together."""
        log = []

        async def async_log(a, val, b):
            log.append(f"{a}:{val}:{b}")

        result = await let(5).aapply(async_log, 10, result_kw="val", b=20).arun()
        assert result == 5
        assert log == ["10:5:20"]


class TestEnsure:
    """Tests for ensure operations."""

    def test_ensure_true_continues(self):
        """Test ensure with True predicate continues."""
        result = let(10).ensure(lambda x: x > 5).bind(lambda x: x * 2).run()
        assert result == 20

    def test_ensure_false_stops(self):
        """Test ensure with False predicate stops."""
        result = let(3).ensure(lambda x: x > 5).bind(lambda x: x * 2).run()
        assert result is None

    def test_ensure_with_default(self):
        """Test ensure with default value."""
        result = let(3).ensure(lambda x: x > 5, default=10).bind(lambda x: x * 2).run()
        assert result == 20

    def test_ensure_bool_value(self):
        """Test ensure with direct boolean value."""
        result = let(42).ensure(True).bind(lambda x: x + 1).run()
        assert result == 43

    def test_ensure_false_value(self):
        """Test ensure with False boolean value."""
        result = let(42).ensure(False).run()
        assert result is None

    def test_ensure_with_args(self):
        """Test ensure with additional arguments."""
        result = let(10).ensure(lambda x, min_val: x >= min_val, 5).run()
        assert result == 10

    def test_ensure_with_kwargs(self):
        """Test ensure with keyword arguments."""
        result = (
            let(10)
            .ensure(lambda x, min_val, max_val: min_val <= x <= max_val, min_val=5, max_val=15)
            .run()
        )
        assert result == 10

    def test_ensure_with_result_kw(self):
        """Test ensure with result_kw."""
        result = (
            let(10)
            .ensure(lambda threshold, val: val > threshold, result_kw="val", threshold=5)
            .run()
        )
        assert result == 10

    def test_ensure_with_args_and_kwargs(self):
        """Test ensure with both positional and keyword arguments."""
        result = let(10).ensure(lambda x, a, b, c: x > a and x < b and x != c, 5, b=20, c=15).run()
        assert result == 10

    def test_ensure_with_args_kwargs_and_result_kw(self):
        """Test ensure with args, kwargs, and result_kw together."""
        result = (
            let(10).ensure(lambda a, val, b: val > a and val < b, 5, result_kw="val", b=20).run()
        )
        assert result == 10

    @pytest.mark.asyncio
    async def test_aensure_true_continues(self):
        """Test async ensure with True continues."""

        async def is_positive(x):
            return x > 0

        result = await let(5).aensure(is_positive).arun()
        assert result == 5

    @pytest.mark.asyncio
    async def test_aensure_false_stops(self):
        """Test async ensure with False stops."""

        async def is_positive(x):
            return x > 0

        result = await let(-5).aensure(is_positive).arun()
        assert result is None

    @pytest.mark.asyncio
    async def test_aensure_with_default(self):
        """Test aensure with default value."""

        async def is_even(x):
            return x % 2 == 0

        result = await let(5).aensure(is_even, default=6).arun()
        assert result == 6

    @pytest.mark.asyncio
    async def test_aensure_with_args_and_kwargs(self):
        """Test aensure with both positional and keyword arguments."""

        async def check_range(x, a, b, c):
            return x > a and x < b and x != c

        result = await let(10).aensure(check_range, 5, b=20, c=15).arun()
        assert result == 10

    @pytest.mark.asyncio
    async def test_aensure_with_args_kwargs_and_result_kw(self):
        """Test aensure with args, kwargs, and result_kw together."""

        async def check_range(a, val, b):
            return val > a and val < b

        result = await let(10).aensure(check_range, 5, result_kw="val", b=20).arun()
        assert result == 10


class TestMixedOperations:
    """Tests for mixed bind, apply, and ensure operations."""

    def test_bind_apply_bind_chain(self):
        """Test bind -> apply -> bind chain."""
        log = []
        result = (
            let(5).bind(lambda x: x * 2).apply(lambda x: log.append(x)).bind(lambda x: x + 10).run()
        )
        assert result == 20
        assert log == [10]

    def test_ensure_bind_apply_chain(self):
        """Test ensure -> bind -> apply chain."""
        log = []
        result = (
            let(10)
            .ensure(lambda x: x > 5)
            .bind(lambda x: x * 3)
            .apply(lambda x: log.append(x))
            .run()
        )
        assert result == 30
        assert log == [30]

    def test_bind_ensure_with_default_bind(self):
        """Test bind -> ensure with default -> bind."""
        result = (
            let(5)
            .bind(lambda x: x - 10)
            .ensure(lambda x: x > 0, default=1)
            .bind(lambda x: x * 100)
            .run()
        )
        assert result == 100

    def test_multiple_ensures(self):
        """Test multiple ensure operations."""
        result = (
            let(10).ensure(lambda x: x > 5).ensure(lambda x: x < 20).bind(lambda x: x * 2).run()
        )
        assert result == 20

    def test_multiple_applies(self):
        """Test multiple apply operations."""
        log = []
        result = (
            let(5)
            .apply(lambda x: log.append(f"step1:{x}"))
            .bind(lambda x: x * 2)
            .apply(lambda x: log.append(f"step2:{x}"))
            .bind(lambda x: x + 5)
            .apply(lambda x: log.append(f"step3:{x}"))
            .run()
        )
        assert result == 15
        assert log == ["step1:5", "step2:10", "step3:15"]

    def test_ensure_stops_before_apply(self):
        """Test ensure stops pipeline before apply."""
        log = []
        result = let(3).ensure(lambda x: x > 5).apply(lambda x: log.append(x)).run()
        assert result is None
        assert log == []

    @pytest.mark.asyncio
    async def test_mixed_sync_async_bind(self):
        """Test mixing sync bind with async bind."""

        async def async_double(x):
            return x * 2

        result = await (
            let(5).bind(lambda x: x + 10).abind(async_double).bind(lambda x: x - 5).arun()
        )
        assert result == 25

    @pytest.mark.asyncio
    async def test_mixed_bind_apply_async(self):
        """Test mixing bind and async apply."""
        log = []

        async def async_log(x):
            log.append(x)

        result = await let(5).bind(lambda x: x * 2).aapply(async_log).bind(lambda x: x + 10).arun()
        assert result == 20
        assert log == [10]

    @pytest.mark.asyncio
    async def test_mixed_ensure_async(self):
        """Test mixing sync and async ensure."""

        async def async_is_positive(x):
            return x > 0

        result = await (
            let(10).ensure(lambda x: x > 5).bind(lambda x: x * 2).aensure(async_is_positive).arun()
        )
        assert result == 20

    @pytest.mark.asyncio
    async def test_complex_mixed_chain(self):
        """Test complex chain with mixed operations."""
        log = []

        async def async_multiply(x, factor):
            return x * factor

        result = await (
            let(lambda: 5)
            .bind(lambda x: x + 5)
            .ensure(lambda x: x > 5)
            .apply(lambda x: log.append(f"after_ensure:{x}"))
            .abind(async_multiply, 3)
            .ensure(lambda x: x > 20, default=100)
            .bind(lambda x: x + 10)
            .arun()
        )
        assert result == 40
        assert log == ["after_ensure:10"]


class TestCallbackIntegration:
    """Tests for using Callback objects directly."""

    def test_bind_callback_direct(self):
        """Test binding callback object directly."""
        cb = bind(lambda x: x * 2)
        result = let(5).bind_callback(cb).run()
        assert result == 10

    def test_apply_callback_direct(self):
        """Test applying callback object directly."""
        log = []
        cb = apply(lambda x: log.append(x))
        result = let(42).bind_callback(cb).run()
        assert result == 42
        assert log == [42]

    def test_ensure_callback_direct(self):
        """Test ensure callback object directly."""
        cb = ensure(lambda x: x > 5)
        result = let(10).bind_callback(cb).run()
        assert result == 10

    @pytest.mark.asyncio
    async def test_abind_callback_direct(self):
        """Test async bind callback directly."""

        async def double(x):
            return x * 2

        cb = abind(double)
        result = await let(5).bind_callback(cb).arun()
        assert result == 10


class TestResultMethod:
    """Tests for result() method."""

    def test_result_success(self):
        """Test result() returns Result on success."""
        r = let(5).bind(lambda x: x * 2).result()
        assert isinstance(r, Result)
        assert r.ok is True
        assert r.value == 10
        assert r.error is None

    def test_result_with_error(self):
        """Test result() captures exceptions."""

        def raise_error(x):
            raise ValueError("test error")

        r = let(5).bind(raise_error).result()
        assert isinstance(r, Result)
        assert r.ok is False
        assert r.value is None
        assert isinstance(r.error, ValueError)

    def test_result_with_none(self):
        """Test result() with None value."""
        r = let(5).bind(lambda x: None).result()
        assert r.ok is True
        assert r.value is None

    @pytest.mark.asyncio
    async def test_aresult_success(self):
        """Test aresult() returns Result on success."""

        async def double(x):
            return x * 2

        r = await let(5).abind(double).aresult()
        assert isinstance(r, Result)
        assert r.ok is True
        assert r.value == 10

    @pytest.mark.asyncio
    async def test_aresult_with_error(self):
        """Test aresult() captures exceptions."""

        async def raise_error(x):
            raise RuntimeError("async error")

        r = await let(5).abind(raise_error).aresult()
        assert r.ok is False
        assert isinstance(r.error, RuntimeError)


class TestAllowNone:
    """Tests for allow_none parameter."""

    def test_run_with_allow_none_false(self):
        """Test run with allow_none=False stops on None."""
        result = let(5).bind(lambda x: None).bind(lambda x: 100).run(allow_none=False)
        assert result is None

    def test_run_with_allow_none_true(self):
        """Test run with allow_none=True continues on None."""
        result = let(5).bind(lambda x: None).bind(lambda x: 100).run(allow_none=True)
        assert result == 100

    @pytest.mark.asyncio
    async def test_arun_with_allow_none_true(self):
        """Test arun with allow_none=True."""

        async def return_none(x):
            return None

        result = await let(5).abind(return_none).bind(lambda x: 100).arun(allow_none=True)
        assert result == 100

    def test_bind_allow_none_overrides_pipeline(self):
        """Test bind's allow_none True overrides pipeline setting False."""
        result = (
            let(5).bind(lambda x: None, allow_none=True).bind(lambda x: 100).run(allow_none=False)
        )
        assert result == 100

    def test_bind_allow_none_false_overrides_pipeline_true(self):
        """Test bind's allow_none False overrides pipeline setting True."""
        result = (
            let(5).bind(lambda x: None, allow_none=False).bind(lambda x: 100).run(allow_none=True)
        )
        assert result is None


class TestIsAsync:
    """Tests for async detection."""

    def test_is_async_false_for_sync_pipeline(self):
        """Test is_async is False for sync operations."""
        p = let(5).bind(lambda x: x * 2)
        assert p.is_async is False

    def test_is_async_true_after_abind(self):
        """Test is_async becomes True after abind."""

        async def double(x):
            return x * 2

        p = let(5).abind(double)
        assert p.is_async is True

    def test_is_async_true_after_aapply(self):
        """Test is_async becomes True after aapply."""

        async def log(x):
            pass

        p = let(5).aapply(log)
        assert p.is_async is True

    def test_is_async_true_after_aensure(self):
        """Test is_async becomes True after aensure."""

        async def check(x):
            return True

        p = let(5).aensure(check)
        assert p.is_async is True

    def test_run_detects_sync_automatically(self):
        """Test run() automatically uses arun() when is_async is True."""

        def double(x):
            return x * 2

        result = let(5).bind(double).run()
        assert result == 10

    @pytest.mark.asyncio
    async def test_run_detects_async_automatically(self):
        """Test run() automatically uses arun() when is_async is True."""

        async def double(x):
            return x * 2

        result = await let(5).abind(double).run()
        assert result == 10
