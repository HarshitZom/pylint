# Licensed under the GPL: https://www.gnu.org/licenses/old-licenses/gpl-2.0.html
# For details: https://github.com/pylint-dev/pylint/blob/main/LICENSE
# Copyright (c) https://github.com/pylint-dev/pylint/blob/main/CONTRIBUTORS.txt

"""Tests for argument transformer functions."""

import re

import pytest

from pylint.config.argument import _regexp_csv_transfomer, _regexp_paths_csv_transfomer


class TestRegexpCsvTransformer:
    """Tests for _regexp_csv_transfomer function."""

    def test_simple_patterns(self) -> None:
        """Test parsing of simple comma-separated patterns."""
        result = _regexp_csv_transfomer("foo,bar,baz")
        assert len(result) == 3
        assert result[0].pattern == "foo"
        assert result[1].pattern == "bar"
        assert result[2].pattern == "baz"

    def test_patterns_with_spaces(self) -> None:
        """Test parsing patterns with spaces around commas."""
        result = _regexp_csv_transfomer("foo, bar , baz")
        assert len(result) == 3
        assert result[0].pattern == "foo"
        assert result[1].pattern == "bar"
        assert result[2].pattern == "baz"

    def test_quoted_pattern_with_comma(self) -> None:
        """Test parsing quoted pattern containing a comma (e.g., regex quantifiers)."""
        # This is the main fix: patterns with commas need to be quoted
        result = _regexp_csv_transfomer('"foo{1,3}"')
        assert len(result) == 1
        assert result[0].pattern == "foo{1,3}"
        # Verify it's a valid regex that works
        # foo{1,3} means 'fo' followed by 1-3 'o's
        assert result[0].match("foo")    # fo + o
        assert result[0].match("fooo")   # fo + oo
        assert result[0].match("foooo")  # fo + ooo

    def test_multiple_quoted_patterns_with_commas(self) -> None:
        """Test multiple quoted patterns with commas."""
        result = _regexp_csv_transfomer('"foo{1,3}","bar{2,4}"')
        assert len(result) == 2
        assert result[0].pattern == "foo{1,3}"
        assert result[1].pattern == "bar{2,4}"

    def test_mixed_quoted_and_unquoted(self) -> None:
        """Test mix of quoted and unquoted patterns."""
        result = _regexp_csv_transfomer('simple,"with{1,3}",another')
        assert len(result) == 3
        assert result[0].pattern == "simple"
        assert result[1].pattern == "with{1,3}"
        assert result[2].pattern == "another"

    def test_pattern_with_capture_group_and_comma(self) -> None:
        """Test the exact pattern from the bug report."""
        result = _regexp_csv_transfomer('"(foo{1,3})"')
        assert len(result) == 1
        assert result[0].pattern == "(foo{1,3})"
        # Verify it works as expected
        match = result[0].match("foo")
        assert match is not None
        assert match.group(1) == "foo"

    def test_complex_regex_patterns(self) -> None:
        """Test complex regex patterns with various features."""
        result = _regexp_csv_transfomer('"test[a-z]{2,5}","foo|bar","baz\\d{1,3}"')
        assert len(result) == 3
        assert result[0].pattern == "test[a-z]{2,5}"
        assert result[1].pattern == "foo|bar"
        assert result[2].pattern == "baz\\d{1,3}"

    def test_empty_string(self) -> None:
        """Test empty string input."""
        result = _regexp_csv_transfomer("")
        assert len(result) == 0

    def test_single_pattern(self) -> None:
        """Test single pattern without comma."""
        result = _regexp_csv_transfomer("foobar")
        assert len(result) == 1
        assert result[0].pattern == "foobar"

    def test_invalid_regex_raises_error(self) -> None:
        """Test that invalid regex patterns raise appropriate errors."""
        with pytest.raises(Exception):  # argparse.ArgumentTypeError
            _regexp_csv_transfomer("(unclosed")

    def test_double_quotes_required_for_commas(self) -> None:
        """Test that double quotes are required to escape commas in CSV."""
        # Python's csv module only treats double quotes as special
        # Single quotes don't escape commas, so this gets split
        result = _regexp_csv_transfomer("'foo{1,3}'")
        # This will be split into two patterns: "'foo{1" and "3}'"
        assert len(result) == 2

    def test_whitespace_handling(self) -> None:
        """Test proper handling of whitespace."""
        result = _regexp_csv_transfomer('  "foo{1,3}"  ,  bar  ')
        assert len(result) == 2
        assert result[0].pattern == "foo{1,3}"
        assert result[1].pattern == "bar"


class TestRegexpPathsCsvTransformer:
    """Tests for _regexp_paths_csv_transfomer function."""

    def test_simple_path_patterns(self) -> None:
        """Test parsing of simple comma-separated path patterns."""
        result = _regexp_paths_csv_transfomer("foo,bar")
        assert len(result) == 2

    def test_quoted_path_pattern_with_comma(self) -> None:
        """Test parsing quoted path pattern containing a comma."""
        result = _regexp_paths_csv_transfomer('"path{1,3}"')
        assert len(result) == 1

    def test_empty_string(self) -> None:
        """Test empty string input."""
        result = _regexp_paths_csv_transfomer("")
        assert len(result) == 0
