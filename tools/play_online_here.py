"""Plays New Blood online between two copies on this PC, over a network made worse on purpose.

    python tools/play_online_here.py --game <folder of the built game> [--lag 40] [--jitter 10]
        [--loss 5] [--delay 4] [--retraces 3600] [--operation 1-2] [--real-time] [--wii-remote 1|2|both]
        [--work <folder>]

Each copy is one player and has its own bot; only the controls travel between them (NB_NET,
patches/wiicompiled/online-lockstep.patch), through a relay here that delays, reorders and drops
packets. With --wii-remote a bot plays as if with a real Wii Remote, so what travels is what its sensors
feel (patches/wiicompiled/online-real-wii-remotes.patch). Both must connect, stay connected and have
the same memory at every sample. The exit code is 0 only then. Nothing leaves this PC. See
docs/ONLINE_PLAY.md.

Dos copias juegan en línea en esta PC, con una red empeorada a propósito, y su memoria debe coincidir.
"""

import argparse
import heapq
import random
import re
import select
import socket
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from compare_deterministic_runs import first_difference, prepare_copy, read_samples, start  # noqa: E402
from play_with_bot import wait_for  # noqa: E402

HERE = "127.0.0.1"
TROUBLE = re.compile(r"\[net\] .*(?:at rest from here on|DESYNC|not the same).*")
WAITS = re.compile(r"\[net\] retrace=(\d+) waits=(\d+) waited=(\d+) ms longest=(\d+) ms")


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        probe.bind((HERE, 0))
        return probe.getsockname()[1]


class Relay(threading.Thread):
    """Between the second player, who sends to `port`, and the first one, at `listener`."""

    def __init__(self, listener: int, lag: float, jitter: float, loss: float, seed: int = 1):
        super().__init__(daemon=True)
        self.listener = (HERE, listener)
        self.lag, self.jitter, self.loss = lag / 1000, jitter / 1000, loss / 100
        self.random = random.Random(seed)
        self.front, self.back = (socket.socket(socket.AF_INET, socket.SOCK_DGRAM) for _ in range(2))
        for side in (self.front, self.back):
            side.bind((HERE, 0))
        self.port = self.front.getsockname()[1]
        self.passed = self.dropped = 0
        self.stopping = False

    def run(self) -> None:
        waiting: list[tuple] = []
        joiner = None
        order = 0
        while not self.stopping:
            now = time.perf_counter()
            while waiting and waiting[0][0] <= now:
                _, _, side, data, to = heapq.heappop(waiting)
                side.sendto(data, to)
            pause = min(0.05, waiting[0][0] - now) if waiting else 0.05
            for side in select.select([self.front, self.back], [], [], max(0, pause))[0]:
                try:
                    data, sender = side.recvfrom(65536)
                except ConnectionResetError:  # Windows: that copy is not listening yet
                    continue
                if side is self.front:
                    joiner = sender
                    out, to = self.back, self.listener
                else:
                    out, to = self.front, joiner
                if to is None or self.random.random() < self.loss:
                    self.dropped += 1
                    continue
                self.passed += 1
                order += 1
                late = self.lag + self.random.uniform(-self.jitter, self.jitter)
                heapq.heappush(waiting, (time.perf_counter() + max(0, late), order, out, data, to))
        self.front.close()
        self.back.close()


def troubles(name: str, log: str) -> list[str]:
    """What went wrong with the connection, from a copy's log."""
    found = [f"{name}: {match}" for match in TROUBLE.findall(log)]
    if "[net] connected" not in log:
        found.append(f"{name}: never connected")
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--game", required=True, type=Path, help="the folder of the built game")
    parser.add_argument("--executable", default="TraumaCenterNB.exe")
    parser.add_argument("--lag", type=float, default=40, help="milliseconds each way")
    parser.add_argument("--jitter", type=float, default=10, help="up to this many more or fewer")
    parser.add_argument("--loss", type=float, default=5, help="packets lost, out of 100")
    parser.add_argument("--delay", type=int, default=4, help="retraces from a control to its effect")
    parser.add_argument("--retraces", type=int, default=3600, help="how long to play (60 are a second)")
    parser.add_argument("--operation", default="1-2", help="chapter-episode where it starts")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--real-time", action="store_true", help="at the game's speed, to feel the network")
    parser.add_argument("--wii-remote", choices=("1", "2", "both"), help="who plays as with a Wii Remote")
    parser.add_argument("--timeout", type=float, default=300)
    parser.add_argument("--work", type=Path, help="a new folder for the copies (default: a temporary one)")
    arguments = parser.parse_args()
    if not re.fullmatch(r"\d+-\d+", arguments.operation):
        parser.error("--operation is chapter-episode, such as 1-2")

    chapter, episode = arguments.operation.split("-")
    settings = [
        "[mods] new_blood_quick_start = true",
        f"[mods] new_blood_quick_chapter = {chapter}.0",
        f"[mods] new_blood_quick_episode = {episode}.0",
        "[mods] new_blood_quick_surgeon = 1.0",
        "[mods] new_blood_quick_players = 2.0",
    ]
    work = (arguments.work or Path(tempfile.mkdtemp(prefix="online-"))).resolve()
    print(f"the copies are in {work}", flush=True)
    listener = free_port()
    relay = Relay(listener, arguments.lag, arguments.jitter, arguments.loss, arguments.seed)
    relay.start()
    copies = []
    try:
        for index, place in enumerate((f"listen:{HERE}:{listener}", f"{HERE}:{relay.port}")):
            folder = work / f"player{index + 1}"
            prepare_copy(arguments.game, folder, settings)
            controls = {
                "NB_NET": place,
                "NB_NET_DELAY": str(arguments.delay),
                "NB_BOT": str(arguments.seed),
            }
            if arguments.wii_remote in (str(index + 1), "both"):
                controls["NB_NET_AS_REMOTE"] = "1"
            if arguments.real_time:
                controls["NB_DET_FAST"] = None
            copies.append((folder, start(folder, arguments.executable, controls)))
        problems = wait_for(copies, arguments.retraces, arguments.timeout)
    finally:
        for _, game in copies:
            game.kill()
            game.wait()
        relay.stopping = True
        relay.join()

    runs = [read_samples(folder / "fingerprints.txt") for folder, _ in copies]
    difference = first_difference(*runs)
    if difference is not None:
        problems.append(f"DIFFERENT memory from retrace {runs[0][difference][0]}")
    for folder, _ in copies:
        log = (folder / "log.txt").read_text(encoding="utf-8", errors="replace")
        # One copy ends first, so the other can say it is gone after the last sample they share.
        if min(int(run[-1][0]) if run else 0 for run in runs) < arguments.retraces or "DESYNC" in log:
            problems += troubles(folder.name, log)
        for retrace, waits, waited, longest in WAITS.findall(log):
            print(f"{folder.name} up to retrace {retrace}: {waits} waits, {waited} ms, longest {longest} ms")
    print(f"{relay.passed} packets passed, {relay.dropped} dropped; {min(map(len, runs))} samples compared")
    print("; ".join(problems) or "ok")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
