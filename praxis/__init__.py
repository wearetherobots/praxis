"""Praxis — an opinionated framework for prompt engineering.

You cannot ship a prompt you have not specified.
"""

from .ast import Intent
from .compiler import compile_intent
from .lint import lint
from .parser import load, parse
from .targets import TARGETS, resolve

__version__ = "0.1.0"
__all__ = ["Intent", "compile_intent", "lint", "load", "parse", "TARGETS", "resolve"]
