import typing as t
from dataclasses import dataclass

from pyperly.typedefs import U


@dataclass(slots=True, frozen=True)
class Result(t.Generic[U]):
    """Container for pipeline execution results.

    Encapsulates either a successful value or an error from pipeline execution.

    Attributes:
        ok: True if execution succeeded, False if an error occurred.
        value: The result value if successful, None otherwise.
        error: The exception if an error occurred, None otherwise.
    """

    ok: bool
    value: U | None = None
    error: Exception | None = None

    @classmethod
    def new_ok(cls, value: U) -> "Result[U]":
        """Create a successful Result.

        Args:
            value: The success value.

        Returns:
            Result instance with ok=True and the given value.
        """
        return cls(True, value=value)

    @classmethod
    def new_error(cls, error: Exception) -> "Result[U]":
        """Create an error Result.

        Args:
            error: The exception that occurred.

        Returns:
            Result instance with ok=False and the given error.
        """
        return cls(False, error=error)


def xxx(a, b):
    pass
