"""Limits on full runs, so the app is safe on a small shared host by default.

A full default run (1,000 EVs x 100 simulated weeks) holds about 2 GB of
memory and several CPU cores for a minute or more. On a shared host, several
visitors clicking Run at once could exhaust the machine's memory and stop
the app for everyone. So both limits are on unless an environment variable
changes them, and a host needs no configuration to be safe:

``EVFS_MAX_CONCURRENT_RUNS``  full runs allowed at once across all sessions of
                              this server process. Default 1. A Run click
                              beyond it is refused at once with a plain
                              message; it is not queued, because a queued
                              click would hold a script thread and the
                              viewer's page for minutes with no feedback.
``EVFS_MAX_EV_WEEKS``         the largest fleet size x simulated weeks one run
                              may use. Default 15,000 (300 EVs x 50 weeks,
                              about 1.3 GB at peak). A larger draft is refused
                              with a message and a one-click "Run at the
                              hosted size" button.

Set either to a positive whole number to change it, or to ``off`` to remove
it (for a full-size run on your own machine). Anything else raises
``ValueError`` at the Run click, so a misconfigured host fails loudly rather
than running unguarded.

Why a process-wide semaphore and not a queue or a worker pool: Streamlit runs
each session's script in a thread of one process, so one
``threading.BoundedSemaphore`` shared through ``st.cache_resource`` is enough
to count runs across sessions; nothing here runs the model.
"""

from __future__ import annotations

import os
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import streamlit as st

MAX_CONCURRENT_RUNS_ENV = "EVFS_MAX_CONCURRENT_RUNS"
MAX_EV_WEEKS_ENV = "EVFS_MAX_EV_WEEKS"

DEFAULT_LIMITS: dict[str, int] = {MAX_CONCURRENT_RUNS_ENV: 1, MAX_EV_WEEKS_ENV: 15_000}
"""The limits used when the environment variable is unset or empty."""

OFF_VALUES = ("off", "none", "unlimited")
"""Values that switch a limit off (case-insensitive)."""

BUSY_MESSAGE = (
    "Someone else's run is in progress on this hosted demo. Try again in a few minutes. "
    "The current result stays on screen."
)


def env_limit(name: str) -> int | None:
    """The limit in environment variable ``name``, or ``None`` when switched off.

    Unset or empty gives the safe default in ``DEFAULT_LIMITS``; ``off`` gives
    ``None`` (no limit).
    """

    text = os.environ.get(name, "").strip()
    if not text:
        return DEFAULT_LIMITS.get(name)
    if text.lower() in OFF_VALUES:
        return None
    try:
        limit = int(text)
    except ValueError:
        limit = 0
    if limit < 1:
        raise ValueError(f"{name} must be a positive whole number, off or unset, not {text!r}")
    return limit


@st.cache_resource(show_spinner=False)
def _run_slots(limit: int) -> threading.BoundedSemaphore:
    """One semaphore per limit value, shared by every session of this server process."""

    return threading.BoundedSemaphore(limit)


@contextmanager
def run_slot() -> Iterator[bool]:
    """Hold one of the process's run slots for the ``with`` block.

    Yields ``True`` when the run may go ahead (a slot was free, or no limit
    is set) and ``False`` when every slot is taken. It never waits: a busy
    server refuses the click (see the module docstring).
    """

    limit = env_limit(MAX_CONCURRENT_RUNS_ENV)
    if limit is None:
        yield True
        return
    slots = _run_slots(limit)
    if not slots.acquire(blocking=False):
        yield False
        return
    try:
        yield True
    finally:
        slots.release()


def size_refusal(values: dict[str, Any]) -> str | None:
    """Why this draft is too large for the hosted demo, or ``None`` when it may run.

    ``values`` are the draft's editable assumption values by record name; the
    run size is fleet size (EVs) x simulated weeks, in EV-weeks.
    """

    limit = env_limit(MAX_EV_WEEKS_ENV)
    if limit is None:
        return None
    vehicles = int(values["vehicle_count"])
    weeks = int(values["evaluation_world_count"])
    if vehicles * weeks <= limit:
        return None
    return (
        f"This hosted demo limits runs to {limit:,} EV-weeks (fleet size x simulated weeks). "
        f"This draft is {vehicles:,} EVs x {weeks:,} weeks = {vehicles * weeks:,}. "
        "Reduce the fleet size or the weeks, or download the repository to run full-size "
        "forecasts."
    )


def hosted_run_size(values: dict[str, Any], limit: int) -> tuple[int, int]:
    """The largest (fleet size, weeks) pair within the hosted EV-weeks cap ``limit``.

    Used by the run bar's "Run at the hosted size" button, offered after a
    ``size_refusal``, so the refused visitor has a one-click way to see a
    real result instead of downloading the repository. For the default cap
    (15,000 EV-weeks) the hosted size is 300 EVs x 50 weeks: it fills the
    cap exactly and is large enough to show cross-fleet variety and most of
    a year of weeks. Rather than naming 300/50 as a literal pair (which
    would silently break under a different ``EVFS_MAX_EV_WEEKS``), this
    derives the same pair from that decision:
    cap weeks at 50 (never above the draft's own weeks or the limit itself),
    then cap fleet size at 300 (never above the draft's own fleet size or
    what the remaining budget allows at that many weeks). A smaller host
    cap therefore still returns the largest pair that fits, rather than one
    that exceeds it.
    """

    weeks = max(1, min(int(values["evaluation_world_count"]), 50, limit))
    vehicles = max(1, min(int(values["vehicle_count"]), 300, limit // weeks))
    return vehicles, weeks


__all__ = [
    "BUSY_MESSAGE",
    "DEFAULT_LIMITS",
    "MAX_CONCURRENT_RUNS_ENV",
    "MAX_EV_WEEKS_ENV",
    "env_limit",
    "hosted_run_size",
    "run_slot",
    "size_refusal",
]
