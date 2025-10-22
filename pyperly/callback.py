# pyright: strict

import typing as t
from dataclasses import dataclass
from enum import Enum, auto

from pyperly.typedefs import (
    AnyDict,
    AnyTuple,
    AsyncCallable,
    OptionalBool,
    OptionalStr,
    SyncCallable,
    T_Callback,
)


class CallbackType(Enum):
    """Types of callbacks in the pipeline.

    Attributes:
        APPLY: Apply function for side effects without changing pipeline value.
        BIND: Bind function that transforms the pipeline value.
        ENSURE: Ensure predicate that validates the pipeline value.
    """

    APPLY = auto()
    BIND = auto()
    ENSURE = auto()


@dataclass(slots=True, frozen=True)
class CallbackResult(t.Generic[T_Callback]):
    """Result of executing a callback in the pipeline.

    Attributes:
        fn_type: The type of callback (APPLY, BIND, or ENSURE).
        value: The result produced by the callback.
        allow_none: Whether None values are allowed.
        default: Default value to use if result is None.
    """

    fn_type: t.Final[CallbackType]
    value: t.Final[T_Callback]
    allow_none: t.Final[OptionalBool] = None
    default: t.Final[T_Callback | None] = None

    def unwrap(self) -> T_Callback | None:
        """Unwrap the result, returning default if value is None.

        Returns:
            The unwrapped result.
        """
        if self.value is None and self.default is not None:
            return self.default
        return self.value

    @property
    def has_default(self) -> bool:
        """Check if a default value is set.

        Returns:
            True if a default value is set, False otherwise.
        """
        return self.default is not None

    @property
    def is_none(self) -> bool:
        """Check if the value is None.

        Returns:
            True if the value and default are None, False otherwise.
        """
        return self.value is None and self.default is None

    def __repr__(self) -> str:
        return (
            f"CallbackResult("
            f"type={self.fn_type}, "
            f"value={self.value}, "
            f"allow_none={self.allow_none}, "
            f"default={self.default})"
        )

    def __bool__(self) -> bool:
        return bool(self.value)

    def __await__(self) -> t.Generator[t.Any, None, "CallbackResult[T_Callback]"]:
        """Make CallbackResult awaitable by returning itself in a generator.

        Returns:
            Generator that yields this CallbackResult.
        """
        # Create an async function that returns self
        async def _get_result():
            return self

        return _get_result().__await__()


class _AwaitableCallbackResult(t.Generic[T_Callback]):
    """Special CallbackResult that wraps a coroutine and is awaitable."""

    def __init__(
        self,
        fn_type: CallbackType,
        coro: t.Awaitable[T_Callback | None],
        allow_none: OptionalBool = None,
        default: T_Callback | None = None,
    ):
        self.fn_type = fn_type
        self.coro = coro
        self.allow_none = allow_none
        self.default = default

    def __await__(self) -> t.Generator[t.Any, None, CallbackResult[T_Callback | None]]:
        """Await the coroutine and wrap result in CallbackResult."""

        async def _execute():
            value = await self.coro
            return CallbackResult(
                fn_type=self.fn_type,
                value=value,
                allow_none=self.allow_none,
                default=self.default,
            )

        return _execute().__await__()


@dataclass(slots=True)
class Callback(t.Generic[T_Callback]):
    fn_type: t.Final[CallbackType]
    fn: t.Final[SyncCallable[T_Callback | None] | AsyncCallable[T_Callback | None]]
    args: AnyTuple
    kwargs: AnyDict
    is_async: t.Final[bool]
    result_kw: t.Final[OptionalStr] = None
    allow_none: t.Final[OptionalBool] = None
    default: t.Final[T_Callback | None] = None

    def update_args_with_result(self, result: T_Callback | None) -> None:
        """Update function arguments with the pipeline result.

        Args:
            result: The result from the previous pipeline stage.
        """
        if self.result_kw:
            self.kwargs[self.result_kw] = result
        else:
            self.args = (result, *self.args)

    def __call__(
        self,
    ) -> CallbackResult[T_Callback | None] | _AwaitableCallbackResult[T_Callback]:
        """Execute the callback (sync or async).

        Returns:
            The result of the function call, or default if result is None.
            For async callbacks, returns an awaitable CallbackResult.
        """
        if self.is_async:
            # For async callbacks, return an awaitable CallbackResult
            # that will execute async_call when awaited
            fn = t.cast(AsyncCallable[T_Callback | None], self.fn)
            # Create the coroutine but wrap it in CallbackResult
            coro = fn(*self.args, **self.kwargs)

            # Return a special awaitable CallbackResult
            return _AwaitableCallbackResult(
                fn_type=self.fn_type,
                coro=coro,
                allow_none=self.allow_none,
                default=self.default,
            )

        fn = t.cast(SyncCallable[T_Callback | None], self.fn)
        return CallbackResult(
            fn_type=self.fn_type,
            value=fn(*self.args, **self.kwargs),
            allow_none=self.allow_none,
            default=self.default,
        )

    def __repr__(self) -> str:
        return (
            f"Callback("
            f"type={self.fn_type}, "
            f"fn={self.fn.__name__}, "
            f"args={self.args}, "
            f"kwargs={self.kwargs}, "
            f"is_async={self.is_async}, "
            f"result_kw={self.result_kw})"
            f"allow_none={self.allow_none}, "
            f"default={self.default}, "
        )
