"""Runs two copies of the game with the same input and compares their memory.

    python tools/compare_deterministic_runs.py --game <folder of the built game> --script <input.txt>
        [--retraces 2400] [--set "[mods] new_blood_quick_start = true"] [--timeout 90] [--work <folder>]

The game runs in deterministic mode (NB_DET, patches/wiicompiled/deterministic-timing.patch), which
online play needs: both copies must reach every retrace with the same memory. Each copy plays in its
own folder with a copy of the save files, so the player's are never touched. Every line of the input
script is "from to slot x y KEYS stickX stickY": retraces, player 0 or 1, the pointer on the 640x480
picture, and the letters of the buttons held (A B Z C +, or - for none). The work folder is kept, with
each copy's log. The exit code is 0 only when every sample matches.

Corre dos copias del juego con las mismas entradas y compara su memoria, para comprobar el modo
determinista que necesita el juego en línea. Cada copia usa su propia carpeta y sus propias partidas.
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

COPIES = 2
# Written once the disc's files are listed; two copies listing them at once are very slow.
DISC_INDEXED = "disc index"
DISC_INDEX_SECONDS = 60


def read_samples(path: Path) -> list[tuple[str, ...]]:
    """The complete lines of a fingerprint file: retrace, virtual clock, and one hash per memory."""
    if not path.exists():
        return []
    lines = path.read_text(encoding="ascii").splitlines(keepends=True)
    return [tuple(line.split()) for line in lines if line.endswith("\n")]


def first_difference(first: list[tuple[str, ...]], second: list[tuple[str, ...]]) -> int | None:
    """The index of the first sample both runs have and do not agree on, or None."""
    for index, (left, right) in enumerate(zip(first, second, strict=False)):
        if left != right:
            return index
    return None


def prepare_copy(game: Path, folder: Path, settings: list[str]) -> None:
    """A copy of the game with the same save files, and `settings` added to its Config.toml."""
    shutil.copytree(game, folder, ignore=shutil.ignore_patterns("Logs"))
    config = folder / "UserData" / "Config.toml"
    text = config.read_text(encoding="utf-8")
    for setting in settings:
        section, _, value = setting.partition("]")
        header = section + "]"
        if header in text:
            text = text.replace(header, f"{header}\n{value.strip()}", 1)
        else:
            text += f"\n{header}\n{value.strip()}\n"
    config.write_text(text, encoding="utf-8")


def start(folder: Path, executable: str, controls: dict[str, str | None]) -> subprocess.Popen:
    """Starts a copy. `controls` are the variables that say who plays: NB_DET_SCRIPT, NB_BOT or NB_NET.

    One that is None is left out.
    """
    environment = {
        name: value for name, value in os.environ.items() if not name.startswith(("NB_DET", "NB_BOT", "NB_NET"))
    }
    environment |= {
        "NB_DET": "1",
        "NB_DET_FAST": "1",
        "NB_DET_HASH": str(folder / "fingerprints.txt"),
    }
    environment |= controls
    environment = {name: value for name, value in environment.items() if value is not None}
    with (folder / "log.txt").open("wb") as log:
        game = subprocess.Popen(
            [str(folder / executable)], cwd=folder, env=environment, stdout=log, stderr=subprocess.STDOUT
        )
    deadline = time.monotonic() + DISC_INDEX_SECONDS
    while time.monotonic() < deadline and game.poll() is None:
        if DISC_INDEXED in (folder / "log.txt").read_text(encoding="utf-8", errors="replace"):
            break
        time.sleep(0.3)
    return game


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--game", required=True, type=Path, help="the folder of the built game")
    parser.add_argument("--script", required=True, type=Path, help="the input both copies play")
    parser.add_argument("--executable", default="TraumaCenterNB.exe")
    parser.add_argument("--retraces", type=int, default=2400, help="where to stop")
    parser.add_argument("--set", action="append", default=[], help='"[section] key = value" for Config.toml')
    parser.add_argument("--timeout", type=float, default=90, help="seconds, once both copies are running")
    parser.add_argument("--work", type=Path, help="a new folder for the copies (default: a temporary one)")
    arguments = parser.parse_args()

    work = arguments.work or Path(tempfile.mkdtemp(prefix="deterministic-"))
    folders = [work / f"copy{index}" for index in range(COPIES)]
    games = []
    try:
        for folder in folders:
            prepare_copy(arguments.game, folder, arguments.set)
            games.append(
                start(folder, arguments.executable, {"NB_DET_SCRIPT": str(arguments.script.resolve())})
            )
        deadline = time.monotonic() + arguments.timeout
        while time.monotonic() < deadline:
            runs = [read_samples(folder / "fingerprints.txt") for folder in folders]
            if all(run and int(run[-1][0]) >= arguments.retraces for run in runs):
                break
            time.sleep(0.5)
    finally:
        for game in games:
            game.kill()
            game.wait()

    runs = [read_samples(folder / "fingerprints.txt") for folder in folders]
    print(f"the copies are in {work}")
    difference = first_difference(*runs)
    if difference is not None:
        print(
            f"DIFFERENT from retrace {runs[0][difference][0]}:",
            *(run[difference] for run in runs),
            sep="\n  ",
        )
        return 1
    compared = min(len(run) for run in runs)
    reached = int(runs[0][compared - 1][0]) if compared else 0
    print(f"{compared} samples match, up to retrace {reached}")
    if reached < arguments.retraces:
        print(f"but retrace {arguments.retraces} was not reached in time")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
