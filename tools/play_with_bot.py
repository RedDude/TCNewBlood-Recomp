"""Lets a bot play New Blood, to find out whether it closes, freezes or stops being deterministic.

    python tools/play_with_bot.py --game <folder of the built game> [--seeds 1 2 3] [--operation 1-2]
        [--players 2] [--retraces 12000] [--copies 2] [--replay] [--work <folder>]

The bot (NB_BOT, patches/wiicompiled/test-bot.patch) moves the same emulated Wii Remotes a player
does. Each seed is a different play, always the same one for that seed. Two copies play it at once and
their memory must match at every sample; with --replay a third one plays the first's recorded controls,
without the bot, and must match too. A copy that ends by itself has closed, and one with no new sample
for a while is frozen: a crash's message box also keeps the program open. Every copy keeps its log and,
in recording.txt, its controls: `NB_DET_SCRIPT` or compare_deterministic_runs.py play them again.
The exit code is 0 only when every seed went well. See docs/TEST_BOT.md.

Un bot juega New Blood para saber si se cierra, se congela o deja de ser determinista.
"""

import argparse
import re
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from compare_deterministic_runs import first_difference, prepare_copy, read_samples, start  # noqa: E402

FROZEN_SECONDS = 25
REPORT = re.compile(r"\[bot\] retrace=(\d+) operating=(\d) vitals=(-?\d+) chain=(\d+)")
GONE = re.compile(r"\[bot\] retrace=(\d+) gone [0-9a-f]+ type=([0-9a-f]+)")
GEL_ON_THE_SKIN = "33"  # the player's own, not a wound


def summarize(log: str) -> str:
    """What the bot got done, from the lines it leaves in the log."""
    reports = [tuple(map(int, match)) for match in REPORT.findall(log)]
    started = sum(1 for i, now in enumerate(reports) if now[1] and (i == 0 or not reports[i - 1][1]))
    best = max((report[3] for report in reports if report[1]), default=0)
    # Those that go when an operation ends were not treated.
    ends = {report[0] for report in reports if not report[1]}
    treated = sum(1 for at, kind in GONE.findall(log) if int(at) not in ends and kind != GEL_ON_THE_SKIN)
    return f"{started} operations started, best chain {best}, {treated} wounds treated"


def wait_for(copies: list[tuple[Path, object]], retraces: int, timeout: float) -> list[str]:
    """Waits until every copy reaches `retraces`. Answers what went wrong, one line per copy that did."""
    began = time.monotonic()
    seen = {folder: (-1, began) for folder, _ in copies}
    waiting = list(copies)
    problems = []
    while waiting:
        now = time.monotonic()
        for folder, game in list(waiting):
            samples = read_samples(folder / "fingerprints.txt")
            reached = int(samples[-1][0]) if samples else 0
            if reached != seen[folder][0]:
                seen[folder] = (reached, now)
            problem = None
            if reached >= retraces:
                pass
            elif game.poll() == 0:
                problem = (
                    f"ended without an error after retrace {reached}, as when its window is closed by hand"
                )
            elif game.poll() is not None:
                problem = (
                    f"CLOSED by itself after retrace {reached}, exit code {game.returncode & 0xFFFFFFFF:#x}"
                )
            elif now - seen[folder][1] > FROZEN_SECONDS:
                problem = f"FROZEN (or showing a crash) after retrace {reached}"
            elif now - began > timeout:
                problem = f"too slow: only at retrace {reached} after {timeout:.0f} s"
            else:
                continue
            if problem:
                problems.append(f"{folder.name}: {problem}; see {folder / 'log.txt'}")
            waiting.remove((folder, game))
            game.kill()  # done with it: the others go faster
        time.sleep(0.5)
    return problems


def play(arguments: argparse.Namespace, seed: int, work: Path) -> list[str]:
    """One seed. Answers its problems."""
    chapter, episode = arguments.operation.split("-")
    settings = [
        "[mods] new_blood_quick_start = true",
        f"[mods] new_blood_quick_chapter = {chapter}.0",
        f"[mods] new_blood_quick_episode = {episode}.0",
        "[mods] new_blood_quick_surgeon = 1.0",
        f"[mods] new_blood_quick_players = {arguments.players}.0",
        *arguments.set,
    ]
    games = []

    def run(name: str, controls: dict[str, str]) -> tuple[Path, object]:
        folder = work / name
        prepare_copy(arguments.game, folder, settings)
        controls = controls or {"NB_BOT": str(seed), "NB_BOT_RECORD": str(folder / "recording.txt")}
        games.append(start(folder, arguments.executable, controls))
        return folder, games[-1]

    try:
        copies = [run(f"copy{index}", {}) for index in range(arguments.copies)]
        problems = wait_for(copies, arguments.retraces, arguments.timeout)
        # The recording of a copy that ended early stops there, and so would the comparison.
        if arguments.replay and not problems:
            recording = copies[0][0] / "recording.txt"
            copies.append(run("replay", {"NB_DET_SCRIPT": str(recording)}))
            problems += wait_for(copies[-1:], arguments.retraces, arguments.timeout)
    finally:
        for game in games:
            game.kill()
            game.wait()

    first = read_samples(copies[0][0] / "fingerprints.txt")
    for folder, _ in copies[1:]:
        other = read_samples(folder / "fingerprints.txt")
        difference = first_difference(first, other)
        if difference is not None:
            problems.append(f"{folder.name}: DIFFERENT memory from retrace {first[difference][0]}")
    log = (copies[0][0] / "log.txt").read_text(encoding="utf-8", errors="replace")
    compared = min(len(read_samples(folder / "fingerprints.txt")) for folder, _ in copies)
    print(
        f"seed {seed}: {'; '.join(problems) or 'ok'} ({summarize(log)}; {len(copies)} copies, {compared} samples)"
    )
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--game", required=True, type=Path, help="the folder of the built game, with its UserData"
    )
    parser.add_argument("--executable", default="TraumaCenterNB.exe")
    parser.add_argument("--seeds", type=int, nargs="+", default=[1])
    parser.add_argument("--operation", default="1-2", help="chapter-episode where it starts")
    parser.add_argument("--players", type=int, choices=(1, 2), default=1)
    parser.add_argument(
        "--retraces", type=int, default=12000, help="how long to play (60 are a second of game)"
    )
    parser.add_argument("--copies", type=int, default=2, help="1 only looks for crashes")
    parser.add_argument("--replay", action="store_true", help="also play the recorded controls again")
    parser.add_argument("--set", action="append", default=[], help='"[section] key = value" for Config.toml')
    parser.add_argument("--timeout", type=float, default=600, help="seconds for each seed")
    parser.add_argument("--work", type=Path, help="a new folder for the copies (default: a temporary one)")
    arguments = parser.parse_args()
    if not re.fullmatch(r"\d+-\d+", arguments.operation):
        parser.error("--operation is chapter-episode, such as 1-2")

    # Whole paths: each copy runs from its own folder.
    work = (arguments.work or Path(tempfile.mkdtemp(prefix="bot-"))).resolve()
    print(f"the copies are in {work}", flush=True)
    failed = [seed for seed in arguments.seeds if play(arguments, seed, work / f"seed{seed}")]
    if failed:
        print("seeds with problems:", *failed)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
