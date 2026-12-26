"""tools/compare_deterministic_runs.py: how two runs' fingerprints are read and compared.

Cómo se leen y se comparan las huellas de dos corridas.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import compare_deterministic_runs as compare  # noqa: E402


def test_a_line_still_being_written_is_left_out(tmp_path):
    path = tmp_path / "fingerprints.txt"
    path.write_text("60 1000 aa bb\n120 2000 c", encoding="ascii")
    assert compare.read_samples(path) == [("60", "1000", "aa", "bb")]


def test_the_first_difference_is_found_and_a_shorter_run_is_not_one():
    run = [("60", "1", "a", "b"), ("120", "2", "c", "d")]
    assert compare.first_difference(run, run[:1]) is None
    assert compare.first_difference(run, [run[0], ("120", "2", "X", "d")]) == 1
