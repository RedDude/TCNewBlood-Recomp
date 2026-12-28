"""tools/play_online_here.py: the relay between the two copies, and how a bad connection is told.

El relevo entre las dos copias, y cómo se nota una mala conexión.
"""

import socket
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import play_online_here as online  # noqa: E402


def through_a_relay(loss):
    """What the first player gets of one packet, and the second one of the answer (None: nothing)."""
    with (
        socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as first,
        socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as second,
    ):
        for side in (first, second):
            side.bind((online.HERE, 0))
            side.settimeout(0.5 if loss else 5)
        relay = online.Relay(first.getsockname()[1], lag=5, jitter=2, loss=loss)
        relay.start()
        try:
            second.sendto(b"controls", (online.HERE, relay.port))
            data, sender = first.recvfrom(100)
            first.sendto(b"answer", sender)
            return data, second.recvfrom(100)[0]
        except TimeoutError:
            return None
        finally:
            relay.stopping = True
            relay.join()


def test_the_relay_carries_both_ways():
    assert through_a_relay(loss=0) == (b"controls", b"answer")


def test_the_relay_loses_what_it_is_told_to():
    assert through_a_relay(loss=100) is None


def test_a_bad_connection_is_told():
    good = "[net] connected at retrace 1\n[net] retrace=600 waits=0 waited=0 ms longest=0 ms\n"
    assert online.troubles("player1", good) == []
    assert online.troubles("player1", "[bot] hello\n") == ["player1: never connected"]
    desync = good + "[net] DESYNC at retrace 94: memory 1 here and 2 there\n"
    assert online.troubles("player1", desync) == [
        "player1: [net] DESYNC at retrace 94: memory 1 here and 2 there"
    ]
