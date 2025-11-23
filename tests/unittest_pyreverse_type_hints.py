# Copyright (c) 2021 Pierre Sassoulas <pierre.sassoulas@gmail.com>

# Licensed under the GPL: https://www.gnu.org/licenses/old-licenses/gpl-2.0.html
# For details: https://github.com/PyCQA/pylint/blob/master/LICENSE

"""
Unit tests for type hint support in pyreverse.
"""

import os
import astroid
import pytest

from pylint.pyreverse import inspector
from pylint.pyreverse.diadefslib import DefaultDiadefGenerator, DiadefsHandler
from unittest_pyreverse_writer import get_project, Config


@pytest.fixture
def type_hint_project():
    """Create a project with type hints."""
    project = get_project(os.path.join(os.path.dirname(__file__), "data", "type_hint_test.py"), "type_hints")
    linker = inspector.Linker(project)
    linker.visit(project)
    return project


def test_function_parameter_type_hints(type_hint_project):
    """Test that type hints from function parameters are extracted."""
    module = type_hint_project.get_module("type_hint_test")
    klass = module["TypeHintedClass"]

    # Check that instance_attrs_type_hints exists
    assert hasattr(klass, "instance_attrs_type_hints")

    # Check that 'a' has a type hint of 'str'
    assert "a" in klass.instance_attrs_type_hints
    annotation = klass.instance_attrs_type_hints["a"]
    assert annotation.as_string() == "str"


def test_class_variable_type_hints(type_hint_project):
    """Test that class variable type hints are extracted."""
    module = type_hint_project.get_module("type_hint_test")
    klass = module["TypeHintedClass"]

    # Check that locals_type_hints exists
    assert hasattr(klass, "locals_type_hints")

    # Check that 'class_var' has a type hint of 'int'
    assert "class_var" in klass.locals_type_hints
    annotation = klass.locals_type_hints["class_var"]
    assert annotation.as_string() == "int"


def test_annotated_instance_attributes(type_hint_project):
    """Test that annotated instance attributes (self.x: Type = value) are extracted."""
    module = type_hint_project.get_module("type_hint_test")
    klass = module["AnnotatedAttributeClass"]

    assert hasattr(klass, "instance_attrs_type_hints")
    assert "annotated" in klass.instance_attrs_type_hints
    annotation = klass.instance_attrs_type_hints["annotated"]
    assert annotation.as_string() == "str"


def test_type_hints_in_diagram():
    """Test that type hints are properly displayed in class diagrams."""
    from pylint.pyreverse.diagrams import ClassDiagram

    project = get_project(os.path.join(os.path.dirname(__file__), "data", "type_hint_test.py"), "type_hints")
    linker = inspector.Linker(project)
    linker.visit(project)

    config = Config()
    handler = DiadefsHandler(config)
    diadefs = DefaultDiadefGenerator(linker, handler).visit(project)

    # Find the class diagram
    class_diagram = None
    for diagram in diadefs:
        if diagram.TYPE == "class":
            class_diagram = diagram
            break

    assert class_diagram is not None

    # Extract relationships to populate attrs
    class_diagram.extract_relationships()

    # Find TypeHintedClass in the diagram
    type_hinted_class = None
    for obj in class_diagram.objects:
        if obj.node.name == "TypeHintedClass":
            type_hinted_class = obj
            break

    assert type_hinted_class is not None

    # Check that attributes include type hints
    attrs = type_hinted_class.attrs
    assert any("a : str" in attr for attr in attrs), f"Expected 'a : str' in attrs, got {attrs}"
    assert any("b : int" in attr for attr in attrs), f"Expected 'b : int' in attrs, got {attrs}"


def test_mixed_hints_and_inference():
    """Test that type hints take precedence over type inference."""
    code = """
class C:
    def __init__(self, a: str = None):
        self.a = a
"""
    module = astroid.parse(code)
    project = inspector.Project("test")
    project.add_module(module)

    linker = inspector.Linker(project)
    linker.visit(project)

    klass = module.body[0]
    # With type hints, 'a' should be 'str', not inferred as NoneType
    assert hasattr(klass, "instance_attrs_type_hints")
    assert "a" in klass.instance_attrs_type_hints
    assert klass.instance_attrs_type_hints["a"].as_string() == "str"
