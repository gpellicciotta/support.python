"""Decide whether an external link failure of rule MD018 is an error or a warning."""

from __future__ import annotations

from dataclasses import dataclass
import email.utils
import errno
import re
import socket
import ssl
import time
from typing import Iterable, Optional, Tuple, Union
import urllib.error

#: Keyword of the error status list that makes connection errors and timeouts errors.
NETWORK_KEYWORD = "network"
#: Statuses below 500 that are warnings by default: sites answer these to automated clients for working links.
_LENIENT_STATUSES = frozenset({401, 403, 429})
_RE_STATUSES = re.compile(r"^(\d{3})(?:\s*-\s*(\d{3}))?$")
_UNREACHABLE_ERRNOS = frozenset(
    {errno.ENETDOWN, errno.ENETUNREACH, errno.EHOSTDOWN, errno.EHOSTUNREACH, errno.ETIMEDOUT, errno.EADDRNOTAVAIL}
)


@dataclass(frozen=True)
class LinkErrorPolicy:
    """Which link failures are errors; ``ranges`` is None for the default statuses."""

    ranges: Optional[Tuple[Tuple[int, int], ...]] = None
    network: bool = False

    @classmethod
    def parse(cls, entries: Union[str, Iterable[str], None]) -> LinkErrorPolicy:
        """Build the policy from statuses, ranges, and ``network``, as a comma-separated string or a list.

        No entries select the default policy.

        Raises:
            ValueError: An entry is not ``network``, a status from 400 to 999, or an ascending range of them.
        """
        if entries is None:
            return cls()
        items = entries.split(",") if isinstance(entries, str) else entries
        cleaned = [item.strip().lower() for item in items if item.strip()]
        if not cleaned:
            return cls()
        ranges: list[Tuple[int, int]] = []
        for item in cleaned:
            if item == NETWORK_KEYWORD:
                continue
            match = _RE_STATUSES.match(item)
            first, last = (int(match.group(1)), int(match.group(2) or match.group(1))) if match else (0, 0)
            if not 400 <= first <= last:
                raise ValueError(
                    f"Invalid link error status '{item}': use a status of 400 or more, a range such as 500-599, or 'network'"
                )
            ranges.append((first, last))
        return cls(ranges=tuple(ranges), network=NETWORK_KEYWORD in cleaned)

    def status_is_error(self, status: int) -> bool:
        """Return whether an HTTP status is an error; statuses below 400, such as redirect loops, always are."""
        if status < 400:
            return True
        if self.ranges is None:
            return status not in _LENIENT_STATUSES and not 500 <= status <= 599
        return any(first <= status <= last for first, last in self.ranges)


def is_network_failure(exc: BaseException) -> bool:
    """Return whether ``exc`` is a timeout, DNS, or connection failure; certificate and URL problems are not."""
    reason = exc.reason if isinstance(exc, urllib.error.URLError) else exc
    if isinstance(reason, (socket.gaierror, socket.timeout, TimeoutError, ConnectionError, ssl.SSLEOFError)):
        return True
    return isinstance(reason, OSError) and reason.errno in _UNREACHABLE_ERRNOS


def retry_after_seconds(value: Optional[str]) -> Optional[float]:
    """Return the delay a ``Retry-After`` header asks for, in seconds or as an HTTP date, or None when unreadable."""
    if value is None:
        return None
    text = value.strip()
    if text.isdecimal():
        return float(text)
    try:
        return max(0.0, email.utils.parsedate_to_datetime(text).timestamp() - time.time())
    except (TypeError, ValueError):
        return None
