"""Two copies of New Blood on this PC meet in the lobby (F10 > Online), open again and play online.

    python tools/play_lobby_here.py --game <folder of the built game> [--retraces 2400] [--seed 1]
        [--whole-operation] [--operation so:1-2] [--lag 40] [--jitter 10] [--loss 5] [--work <folder>]

Everything goes through a relay that delays, reorders and drops packets, the lobby's too.

The two start with different settings on purpose: language, volume, resolution, mods and window. The
lobby (NB_LOBBY, patches/wiicompiled/online-lobby.patch) must still open two games that stay the same,
and must leave each player's own save and settings as they were. A bot plays for both, and both must
operate. With --whole-operation it stops when the operation ends, and --retraces is the most it plays.
The exit code is 0 only when all of that holds. Nothing leaves this PC. See docs/ONLINE_PLAY.md.

Dos copias con ajustes distintos se encuentran en el lobby, se vuelven a abrir y juegan en línea; su
memoria debe coincidir y las partidas y ajustes de cada jugador deben quedar como estaban.
"""

import argparse
import hashlib
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from compare_deterministic_runs import first_difference, prepare_copy, read_samples  # noqa: E402
from play_online_here import HERE, Relay, free_port, troubles  # noqa: E402

ONLINE = "UserData-Online*"  # player 2's ends in -2
OPERATING = re.compile(r"\[bot\] retrace=(\d+) operating=(\d)")
MEET_SECONDS = 40  # to open, meet and open again
# Added right under each section's title, so they must not be in the copied Config.toml already.
SETTINGS = (
    ["[audio] volume = 0.0"],
    ["[audio] volume = 0.5", "[audio] music_volume = 0.3", "[mods] new_blood_hold_to_skip_text = true"],
)
CHANGES = ({}, {"language": '"spanish"', "resolution_multiplier": "2.0", "window_width": "640", "widescreen": "true"})


def own_files(folder: Path) -> dict[str, str]:
    """A hash of the player's saves, which online play must not touch."""
    root = folder / "UserData" / "NAND"
    return {
        str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(root.rglob("save.dat"))
    }


def operation_ended(log: str) -> int | None:
    """The retrace where the operation ended, or None while it has not."""
    started = False
    for retrace, operating in OPERATING.findall(log):
        if started and operating == "0":
            return int(retrace)
        started = started or operating == "1"
    return None


def idle_players(log: str) -> list[int]:
    """The players who did nothing in the operation: the game can turn the second one's remote away."""
    return [player for player in (1, 2) if not re.search(rf"\[bot\] retrace=\d+ player {player}: ", log)]


def online_log(folder: Path) -> tuple[int | None, str]:
    """The process of the game opened again, and its log."""
    logs = sorted(folder.glob(f"{ONLINE}/Logs/*_pid*/console.log"))
    if not logs:
        return None, ""
    process = int(re.search(r"_pid(\d+)", logs[-1].parent.name)[1])
    return process, logs[-1].read_text(encoding="utf-8", errors="replace")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--game", required=True, type=Path, help="the folder of the built game")
    parser.add_argument("--executable", default="TraumaCenterNB.exe")
    parser.add_argument("--retraces", type=int, default=2400, help="how long to play (60 are a second)")
    parser.add_argument("--whole-operation", action="store_true", help="stop when the operation ends")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--operation", help="such as 1-3, or so:1-2 for one of Second Opinion's")
    parser.add_argument("--lag", type=float, default=40, help="milliseconds each way")
    parser.add_argument("--jitter", type=float, default=10, help="up to this many more or fewer")
    parser.add_argument("--loss", type=float, default=5, help="packets lost, out of 100")
    parser.add_argument("--timeout", type=float, default=90)
    parser.add_argument("--work", type=Path, help="a new folder for the copies (default: a temporary one)")
    arguments = parser.parse_args()

    work = (arguments.work or Path(tempfile.mkdtemp(prefix="lobby-"))).resolve()
    print(f"the copies are in {work}", flush=True)
    port = free_port()
    relay = Relay(port, arguments.lag, arguments.jitter, arguments.loss, arguments.seed)
    relay.start()
    folders = [work / "player1", work / "player2"]
    games, before, problems = [], [], []
    try:
        for folder, place, added, changed in zip(
            folders, (f"host:{HERE}:{port}", f"{HERE}:{relay.port}"), SETTINGS, CHANGES, strict=True
        ):
            prepare_copy(arguments.game, folder, added)
            config = folder / "UserData" / "Config.toml"
            text = config.read_text(encoding="utf-8")
            for key, value in changed.items():
                # The [launcher] section has a language of its own, in two letters.
                text = re.sub(rf'^{key} = (?!"..")[^\n]*', f"{key} = {value}", text, flags=re.MULTILINE)
            config.write_text(text, encoding="utf-8")
            before.append(own_files(folder))
            environment = {k: v for k, v in os.environ.items() if not k.startswith("NB_") or k == "NB_DET_DUMP"}
            environment |= {
                "NB_LOBBY": place,
                "NB_BOT": str(arguments.seed),
                "NB_DET_FAST": "1",
                "NB_DET_HASH": str(folder / "fingerprints.txt"),
            }
            if arguments.operation:
                environment["NB_LOBBY_OPERATION"] = arguments.operation
            with (folder / "log.txt").open("wb") as log:
                games.append(
                    subprocess.Popen(
                        [str(folder / arguments.executable)],
                        cwd=folder, env=environment, stdout=log, stderr=subprocess.STDOUT,
                    )
                )  # fmt: skip
        began = time.monotonic()
        deadline = began + arguments.timeout
        while time.monotonic() < deadline:
            runs = [read_samples(folder / "fingerprints.txt") for folder in folders]
            if all(run and int(run[-1][0]) >= arguments.retraces for run in runs):
                break
            if arguments.whole_operation and all(operation_ended(online_log(folder)[1]) for folder in folders):
                break
            if any("at rest from here on" in online_log(folder)[1] for folder in folders):
                break
            if time.monotonic() - began > MEET_SECONDS and not all(online_log(folder)[1] for folder in folders):
                problems.append(f"the games had not opened again after {MEET_SECONDS} s")
                break
            time.sleep(0.5)
        else:
            problems.append(f"retrace {arguments.retraces} was not reached in time")
    finally:
        for folder, game in zip(folders, games, strict=False):
            if game.poll() is None:
                game.kill()
                problems.append(f"{folder.name}: the first game did not close by itself")
            again = online_log(folder)[0]
            if again is not None:
                try:
                    os.kill(again, signal.SIGTERM)
                except OSError:
                    problems.append(f"{folder.name}: the game opened again had closed already")

    relay.stopping = True
    relay.join()
    runs = [read_samples(folder / "fingerprints.txt") for folder in folders]
    difference = first_difference(*runs)
    if difference is not None:
        problems.append(f"DIFFERENT memory from retrace {runs[0][difference][0]}")
    ends = [operation_ended(online_log(folder)[1]) for folder in folders]
    if arguments.whole_operation:
        if None in ends:
            problems.append("the operation did not end")
        else:
            print(f"the operation ended at retrace {ends[0]}")
            if ends[0] != ends[1]:
                problems.append(f"it ended at different retraces: {ends}")
    # The last retrace that had to be reached: the end of the operation is enough when that was asked for.
    wanted = ends[0] if arguments.whole_operation and None not in ends else arguments.retraces
    for folder, saves in zip(folders, before, strict=True):
        if own_files(folder) != saves:
            problems.append(f"{folder.name}: the player's own save changed")
        log = online_log(folder)[1]
        problems += [f"{folder.name}: player {player} never operated" for player in idle_players(log)]
        # Samples come every 60 retraces, so the last one can be just before the end.
        if min(int(run[-1][0]) if run else 0 for run in runs) < wanted - 60 or "DESYNC" in log:
            problems += troubles(folder.name, log)
    print(f"{min(map(len, runs))} samples compared; {relay.passed} packets passed, {relay.dropped} dropped")
    print("; ".join(problems) or "ok")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
