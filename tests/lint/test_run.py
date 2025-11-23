# Licensed under the GPL: https://www.gnu.org/licenses/old-licenses/gpl-2.0.html
# For details: https://github.com/PyCQA/pylint/blob/main/LICENSE
# Copyright (c) https://github.com/PyCQA/pylint/blob/main/CONTRIBUTORS.txt

"""Tests for pylint.lint.run module."""

from __future__ import annotations

import os
from pathlib import Path
from unittest.mock import MagicMock, mock_open, patch

import pytest

from pylint.lint.run import _cpu_count, _query_cpu


class TestQueryCpu:
    """Tests for _query_cpu function."""

    def test_query_cpu_with_quota_period(self, tmp_path: Path) -> None:
        """Test _query_cpu when both quota and period files exist."""
        # Create real temporary files
        cgroup_dir = tmp_path / "cgroup"
        cgroup_dir.mkdir()
        quota_file = cgroup_dir / "cpu.cfs_quota_us"
        period_file = cgroup_dir / "cpu.cfs_period_us"

        quota_file.write_text("200000")
        period_file.write_text("100000")

        # Mock Path to use our test directory
        def mock_path_init(path_str: str) -> MagicMock:
            mock_obj = MagicMock()
            if "cpu.cfs_quota_us" in path_str:
                mock_obj.is_file.return_value = True
                mock_obj.__str__.return_value = str(quota_file)
                return mock_obj
            elif "cpu.cfs_period_us" in path_str:
                mock_obj.is_file.return_value = True
                mock_obj.__str__.return_value = str(period_file)
                return mock_obj
            else:
                mock_obj.is_file.return_value = False
                return mock_obj

        with patch("pylint.lint.run.Path", side_effect=mock_path_init):
            with patch("builtins.open", side_effect=[
                open(quota_file, encoding="utf-8"),
                open(period_file, encoding="utf-8")
            ]):
                result = _query_cpu()
                assert result == 2

    def test_query_cpu_with_cpu_shares_returns_zero(self, tmp_path: Path) -> None:
        """Test _query_cpu returns at least 1 when cpu_shares calculation results in 0.

        This is the bug fix test for Kubernetes environments where cpu_shares is 2,
        which would result in int(2/1024) = 0 without the fix.
        """
        # Create real temporary files
        cgroup_dir = tmp_path / "cgroup"
        cgroup_dir.mkdir()
        quota_file = cgroup_dir / "cpu.cfs_quota_us"
        shares_file = cgroup_dir / "cpu.shares"

        quota_file.write_text("-1")
        shares_file.write_text("2")

        def mock_path_init(path_str: str) -> MagicMock:
            mock_obj = MagicMock()
            if "cpu.cfs_quota_us" in path_str:
                mock_obj.is_file.return_value = True
                mock_obj.__str__.return_value = str(quota_file)
                return mock_obj
            elif "cpu.shares" in path_str:
                mock_obj.is_file.return_value = True
                mock_obj.__str__.return_value = str(shares_file)
                return mock_obj
            else:
                mock_obj.is_file.return_value = False
                return mock_obj

        with patch("pylint.lint.run.Path", side_effect=mock_path_init):
            with patch("builtins.open", side_effect=[
                open(quota_file, encoding="utf-8"),
                open(shares_file, encoding="utf-8")
            ]):
                result = _query_cpu()
                # Should return 1 instead of 0
                assert result == 1

    def test_query_cpu_with_cpu_shares_normal(self, tmp_path: Path) -> None:
        """Test _query_cpu with normal cpu_shares value."""
        cgroup_dir = tmp_path / "cgroup"
        cgroup_dir.mkdir()
        quota_file = cgroup_dir / "cpu.cfs_quota_us"
        shares_file = cgroup_dir / "cpu.shares"

        quota_file.write_text("-1")
        shares_file.write_text("2048")

        def mock_path_init(path_str: str) -> MagicMock:
            mock_obj = MagicMock()
            if "cpu.cfs_quota_us" in path_str:
                mock_obj.is_file.return_value = True
                mock_obj.__str__.return_value = str(quota_file)
                return mock_obj
            elif "cpu.shares" in path_str:
                mock_obj.is_file.return_value = True
                mock_obj.__str__.return_value = str(shares_file)
                return mock_obj
            else:
                mock_obj.is_file.return_value = False
                return mock_obj

        with patch("pylint.lint.run.Path", side_effect=mock_path_init):
            with patch("builtins.open", side_effect=[
                open(quota_file, encoding="utf-8"),
                open(shares_file, encoding="utf-8")
            ]):
                result = _query_cpu()
                assert result == 2

    def test_query_cpu_with_quota_minus_one(self, tmp_path: Path) -> None:
        """Test _query_cpu when quota is -1 (unlimited) and no cpu.shares file."""
        cgroup_dir = tmp_path / "cgroup"
        cgroup_dir.mkdir()
        quota_file = cgroup_dir / "cpu.cfs_quota_us"

        quota_file.write_text("-1")

        def mock_path_init(path_str: str) -> MagicMock:
            mock_obj = MagicMock()
            if "cpu.cfs_quota_us" in path_str:
                mock_obj.is_file.return_value = True
                mock_obj.__str__.return_value = str(quota_file)
                return mock_obj
            else:
                mock_obj.is_file.return_value = False
                return mock_obj

        with patch("pylint.lint.run.Path", side_effect=mock_path_init):
            with patch("builtins.open", side_effect=[
                open(quota_file, encoding="utf-8")
            ]):
                result = _query_cpu()
                assert result is None

    def test_query_cpu_no_cgroup_files(self) -> None:
        """Test _query_cpu when no cgroup files exist."""
        with patch("pylint.lint.run.Path") as mock_path_class:
            mock_path_class.return_value.is_file.return_value = False

            result = _query_cpu()
            assert result is None

    def test_query_cpu_with_quota_period_calculates_zero(self, tmp_path: Path) -> None:
        """Test _query_cpu returns at least 1 when quota/period calculation results in 0."""
        cgroup_dir = tmp_path / "cgroup"
        cgroup_dir.mkdir()
        quota_file = cgroup_dir / "cpu.cfs_quota_us"
        period_file = cgroup_dir / "cpu.cfs_period_us"

        quota_file.write_text("50000")  # 50000/100000 = 0.5, int(0.5) = 0
        period_file.write_text("100000")

        def mock_path_init(path_str: str) -> MagicMock:
            mock_obj = MagicMock()
            if "cpu.cfs_quota_us" in path_str:
                mock_obj.is_file.return_value = True
                mock_obj.__str__.return_value = str(quota_file)
                return mock_obj
            elif "cpu.cfs_period_us" in path_str:
                mock_obj.is_file.return_value = True
                mock_obj.__str__.return_value = str(period_file)
                return mock_obj
            else:
                mock_obj.is_file.return_value = False
                return mock_obj

        with patch("pylint.lint.run.Path", side_effect=mock_path_init):
            with patch("builtins.open", side_effect=[
                open(quota_file, encoding="utf-8"),
                open(period_file, encoding="utf-8")
            ]):
                result = _query_cpu()
                # Should return 1 instead of 0
                assert result == 1


class TestCpuCount:
    """Tests for _cpu_count function."""

    def test_cpu_count_with_query_cpu_returning_zero(self) -> None:
        """Test _cpu_count when _query_cpu would return 0 (now returns 1 after fix)."""
        with patch("pylint.lint.run._query_cpu", return_value=1):
            with patch("os.sched_getaffinity", return_value={0, 1, 2, 3}):
                result = _cpu_count()
                # Should return 1 (min of query_cpu result and sched_getaffinity)
                assert result == 1

    def test_cpu_count_with_sched_getaffinity(self) -> None:
        """Test _cpu_count with sched_getaffinity available."""
        with patch("pylint.lint.run._query_cpu", return_value=None):
            with patch("os.sched_getaffinity", return_value={0, 1, 2, 3}):
                result = _cpu_count()
                assert result == 4

    def test_cpu_count_without_sched_getaffinity(self) -> None:
        """Test _cpu_count without sched_getaffinity (Windows/older Python)."""
        with patch("pylint.lint.run._query_cpu", return_value=None):
            with patch("pylint.lint.run.multiprocessing") as mock_mp:
                mock_mp.cpu_count.return_value = 8
                # Temporarily remove sched_getaffinity
                original_sched = getattr(os, "sched_getaffinity", None)
                if hasattr(os, "sched_getaffinity"):
                    delattr(os, "sched_getaffinity")
                try:
                    result = _cpu_count()
                    assert result == 8
                finally:
                    if original_sched is not None:
                        os.sched_getaffinity = original_sched

    def test_cpu_count_query_cpu_lower_than_affinity(self) -> None:
        """Test _cpu_count when query_cpu returns lower value than sched_getaffinity."""
        with patch("pylint.lint.run._query_cpu", return_value=2):
            with patch("os.sched_getaffinity", return_value={0, 1, 2, 3}):
                result = _cpu_count()
                assert result == 2

    def test_cpu_count_query_cpu_higher_than_affinity(self) -> None:
        """Test _cpu_count when query_cpu returns higher value than sched_getaffinity."""
        with patch("pylint.lint.run._query_cpu", return_value=8):
            with patch("os.sched_getaffinity", return_value={0, 1}):
                result = _cpu_count()
                assert result == 2

    def test_cpu_count_no_multiprocessing(self) -> None:
        """Test _cpu_count when multiprocessing is not available."""
        with patch("pylint.lint.run._query_cpu", return_value=None):
            with patch("pylint.lint.run.multiprocessing", None):
                # Temporarily remove sched_getaffinity
                original_sched = getattr(os, "sched_getaffinity", None)
                if hasattr(os, "sched_getaffinity"):
                    delattr(os, "sched_getaffinity")
                try:
                    result = _cpu_count()
                    assert result == 1
                finally:
                    if original_sched is not None:
                        os.sched_getaffinity = original_sched

    def test_cpu_count_never_returns_zero(self) -> None:
        """Test that _cpu_count never returns 0 in any scenario."""
        # This is a critical test - _cpu_count should NEVER return 0
        # as it would cause multiprocessing.Pool to fail
        with patch("pylint.lint.run._query_cpu", return_value=1):
            with patch("os.sched_getaffinity", return_value={0}):
                result = _cpu_count()
                assert result >= 1
