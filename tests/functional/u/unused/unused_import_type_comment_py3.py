"""Test that type comments with qualified names don't trigger unused-import.

Regression test for https://github.com/PyCQA/pylint/issues/3112
and follow-up issue for qualified type comments like abc.ABC.
"""

import abc
import collections.abc
from abc import ABC

X = ...  # type: abc.ABC
Y = ...  # type: ABC
Z = ...  # type: collections.abc.Mapping
