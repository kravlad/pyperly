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

    async def _get_result(self) -> "CallbackResult[T_Callback]":
        return self

    def __await__(self) -> t.Generator[t.Any, None, "CallbackResult[T_Callback]"]:
        """Make CallbackResult awaitable by returning itself in a generator.

        Returns:
            Generator that yields this CallbackResult.
        """

        return self._get_result().__await__()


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

    def sync_call(self) -> CallbackResult[T_Callback | None]:
        """
        Execute a synchronous callback function and wrap the result.

        This method calls the stored synchronous function with its arguments and keyword
        arguments, then wraps the return value in a CallbackResult object that handles
        optional values and defaults.

        Returns:
            CallbackResult[T_Callback | None]: A result object containing:
                - fn_type: The type of the callback function
                - value: The return value from executing the callback
                - allow_none: Whether None values are permitted
                - default: The default value to use if needed
        Note:
            The function is cast to SyncCallable[T_Callback | None] before execution
            to ensure proper type handling.
        """
        fn = t.cast(SyncCallable[T_Callback | None], self.fn)
        v = fn(*self.args, **self.kwargs)
        return CallbackResult(
            fn_type=self.fn_type,
            value=v,
            allow_none=self.allow_none,
            default=self.default,
        )

    async def async_call(self) -> CallbackResult[T_Callback | None]:
        """
        Execute an asynchronous callback function and wrap the result.

        This method calls the stored asynchronous function with its arguments and keyword
        arguments, then wraps the return value in a CallbackResult object that handles
        optional values and defaults.

        Returns:
            CallbackResult[T_Callback | None]: A result object containing:
                - fn_type: The type of the callback function
                - value: The return value from executing the callback
                - allow_none: Whether None values are permitted
                - default: The default value to use if needed

        Note:
            The function is cast to AsyncCallable[T_Callback | None] before execution
            to ensure proper type handling.
        """
        fn = t.cast(AsyncCallable[T_Callback | None], self.fn)
        v = await fn(*self.args, **self.kwargs)
        return CallbackResult(
            fn_type=self.fn_type,
            value=v,
            allow_none=self.allow_none,
            default=self.default,
        )

    def __call__(
        self,
    ) -> (
        CallbackResult[T_Callback | None]
        | t.Coroutine[t.Any, t.Any, CallbackResult[T_Callback | None]]  # noqa: W503
    ):
        """
        Execute the callback function synchronously or asynchronously based on its type.

        This method serves as the main entry point for executing the callback. It automatically
        determines whether to call the synchronous or asynchronous version based on the
        callback's async nature.

        Returns:
            CallbackResult[T_Callback | None] | t.Coroutine[t.Any, t.Any,
            CallbackResult[T_Callback | None]]:
                If the callback is synchronous, returns a CallbackResult directly.
                If the callback is asynchronous, returns a coroutine that when awaited
                yields a CallbackResult.

        Note:
            The return type is determined by the `is_async` property of the callback.
            Synchronous callbacks will return immediately, while asynchronous callbacks
            must be awaited.
        """

        return self.async_call() if self.is_async else self.sync_call()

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
