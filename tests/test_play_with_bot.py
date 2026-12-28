"""tools/play_with_bot.py: how a run that ended badly is told from a good one.

Cómo se distingue una corrida que terminó mal de una buena.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import play_with_bot as bot  # noqa: E402


class Game:
    def __init__(self, returncode):
        self.returncode = returncode

    def poll(self):
        return self.returncode

    def kill(self):
        pass


def problems(tmp_path, reached, returncode):
    (tmp_path / "fingerprints.txt").write_text(f"{reached} 1 a b\n", encoding="ascii")
    return bot.wait_for([(tmp_path, Game(returncode))], retraces=600, timeout=60)


def test_a_copy_that_gets_there_is_fine(tmp_path):
    assert problems(tmp_path, 600, None) == []


def test_a_crash_and_a_closed_window_are_told_apart(tmp_path):
    assert "CLOSED by itself after retrace 60, exit code 0xc0000005" in problems(tmp_path, 60, 0xC0000005)[0]
    assert "closed by hand" in problems(tmp_path, 60, 0)[0]


def test_a_copy_without_new_samples_is_frozen(tmp_path, monkeypatch):
    monkeypatch.setattr(bot, "FROZEN_SECONDS", -1)
    assert "FROZEN" in problems(tmp_path, 60, None)[0]


def test_the_log_says_what_the_bot_did():
    log = "".join(
        f"[bot] retrace={r} operating={o} vitals=99 chain={c} tool=0\n"
        for r, o, c in [(1, 1, 0), (600, 1, 3), (700, 0, 0), (900, 1, 1)]
    )
    assert bot.summarize(log) == "2 operations started, best chain 3, 0 wounds treated"


def test_only_wounds_treated_during_an_operation_count():
    log = (
        "[bot] retrace=345 operating=1 vitals=0 chain=0 tool=0\n"
        "[bot] retrace=497 gone 80f30694 type=23\n"
        "[bot] retrace=510 gone 80f391e0 type=33\n"  # gel on the skin
        "[bot] retrace=900 gone 80f34760 type=1e\n"
        "[bot] retrace=5566 gone 80f51490 type=67\n"  # the operation ended with it there
        "[bot] retrace=5566 operating=0 vitals=0 chain=0 tool=0\n"
    )
    assert bot.summarize(log) == "1 operations started, best chain 0, 2 wounds treated"
