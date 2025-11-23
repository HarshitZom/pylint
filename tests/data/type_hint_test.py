"""Test module for type hint support in pyreverse."""
from typing import Optional, List


class TypeHintedClass:
    """Class with various type hints."""

    # Class variable with type hint
    class_var: int = 10
    class_var_no_value: str

    def __init__(self, a: str = None, b: int = 0, c: Optional[List[str]] = None):
        """Initialize with type-hinted parameters.

        This is the main test case from the issue - parameters with type hints
        and default values including None.
        """
        self.a = a  # Should show 'a : str' not 'a : NoneType'
        self.b = b  # Should show 'b : int'
        self.c = c  # Should show 'c : Optional[List[str]]'
        self.no_hint = "test"  # Should infer as 'str'

    def method_with_hints(self, x: float) -> float:
        """Method with type hints."""
        return x * 2.0


class AnnotatedAttributeClass:
    """Class with annotated instance attributes."""

    def __init__(self):
        """Initialize with annotated attributes."""
        self.annotated: str = None  # Should show 'annotated : str'
        self.inferred = "test"  # Should show 'inferred : str'


class MixedClass:
    """Class with both type hints and inferred types."""

    member: int = 5

    def __init__(self, val: str):
        """Mix of hints and inferred."""
        self.hinted = val  # Should use hint from parameter
        self.explicit: int = 10  # Should use explicit annotation
        self.inferred = []  # Should infer as list
