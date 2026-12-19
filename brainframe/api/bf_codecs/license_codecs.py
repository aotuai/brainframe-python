from datetime import date, datetime
from typing import Optional
from enum import Enum

from dataclasses import dataclass

from .base_codecs import Codec


@dataclass
class LicenseTerms(Codec):
    """The terms of the currently active license."""

    online_checkin: bool
    """If True, the server will check in with a remote licensing server to
    verify license terms.
    """

    max_streams: int
    """The maximum number of streams that may have analysis enabled at any
    given time.
    """

    journal_max_allowed_age: float
    """The maximum amount of time in seconds that the server may hold data
    in the journal for.
    """

    expiration_date: Optional[date]
    """The date that this license expires, or None if the license is
    perpetual.
    """

    talkdown_app_streams: Optional[int] = None
    """The number of streams that the Talkdown.ai App may react on, or None
    when the license does not state it (no limit)."""

    voice_streams: Optional[int] = None
    """The number of streams that Voice Talkdown may play audio on, or None
    when the license does not state it (no limit)."""

    plan: Optional[str] = None
    """The plan of the license (developer_free, commercial_free, perpetual or
    monthly), or None for a license that does not state one."""

    def to_dict(self) -> dict:
        d = dict(self.__dict__)
        if self.expiration_date is not None:
            d["expiration_date"] = self.expiration_date.isoformat()
        return d

    @staticmethod
    def from_dict(d: dict) -> "LicenseTerms":
        expiration_date = None
        if d["expiration_date"] is not None:
            # TODO: Switch to date.fromisoformat when we're on Python >= 3.7
            expiration_date = datetime.strptime(
                d["expiration_date"], DATE_FORMAT).date()

        terms = LicenseTerms(
            online_checkin=d["online_checkin"],
            max_streams=d["max_streams"],
            journal_max_allowed_age=d["journal_max_allowed_age"],
            expiration_date=expiration_date,
            talkdown_app_streams=d.get("talkdown_app_streams"),
            voice_streams=d.get("voice_streams"),
            plan=d.get("plan"),
        )
        return terms


@dataclass
class LicenseInfo(Codec):
    """Information on the licensing status of the server"""

    class State(Enum):
        VALID = "valid"
        """A valid license is loaded, features should be enabled"""
        INVALID = "invalid"
        """A license was provided, but did not pass validation"""
        EXPIRED = "expired"
        """A license was provided, but it has expired"""
        MISSING = "missing"
        """No license was provided"""
        GRACE = "grace"
        """The license could not be validated in time, and the grace period before it stops is running. Features stay
        enabled, like VALID."""

    state: State
    """The licensing state of the server."""

    terms: Optional[LicenseTerms]
    """The active license terms of the server, or None if no license is
    loaded.
    """

    def to_dict(self) -> dict:
        return {
            "state": self.state.value,
            "terms": self.terms.to_dict() if self.terms else None,
        }

    @staticmethod
    def from_dict(d: dict) -> "LicenseInfo":
        terms = None
        if d["terms"] is not None:
            terms = LicenseTerms.from_dict(d["terms"])

        return LicenseInfo(
            state=LicenseInfo.State(d["state"]),
            terms=terms,
        )


DATE_FORMAT = "%Y-%m-%d"
"""ISO 8601 date format used by the API"""
