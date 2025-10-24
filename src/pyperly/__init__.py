"""Pyperly - A functional pipeline library for Python.

This library provides a fluent API for building composable data processing pipelines
with support for both synchronous and asynchronous operations.

Key Features:
    - Pipeline initialization with let() and alet()
    - Method chaining with / and // operators
    - Support for both sync and async functions
    - Flexible argument passing and binding
    - Error handling and validation with ensure()
    - Side effects with apply()

Example:
    >>> from pyperly import let
    >>> result = let(5).bind(lambda x: x * 2).bind(lambda x: x + 10).run()
    >>> print(result)
    20
"""

__version__ = "0.1.0"

from .pipeline import aapply, abind, aensure, alet, apply, bind, ensure, let

__all__ = [
    "let",
    "alet",
    "bind",
    "abind",
    "ensure",
    "aensure",
    "apply",
    "aapply",
]
