# pyright: strict

import typing as t

P = t.ParamSpec("P")
T = t.TypeVar("T")
U = t.TypeVar("U")
T_Callback = t.TypeVar("T_Callback", covariant=True)

AnyTuple: t.TypeAlias = tuple[t.Any, ...]
AnyDict: t.TypeAlias = dict[str, t.Any]
OptionalBool: t.TypeAlias = bool | None
OptionalStr: t.TypeAlias = str | None
SyncCallable: t.TypeAlias = t.Callable[..., U]
AsyncCallable: t.TypeAlias = t.Callable[..., t.Awaitable[U]]
ComplexTuple: t.TypeAlias = tuple[bool, SyncCallable[U] | AsyncCallable[U], AnyTuple]
BoundCallable: t.TypeAlias = t.Callable[t.Concatenate[T, P], U]
AsyncBoundCallable: t.TypeAlias = t.Callable[t.Concatenate[T, P], t.Awaitable[U]]
