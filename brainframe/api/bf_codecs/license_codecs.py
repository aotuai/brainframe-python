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

    license_version: Optional[str] = None
    """The version of the license format, or None if the server does not say."""

    software_id: Optional[str] = None
    """The software that the license is for, or None if the server does not
    say."""

    activation_required: Optional[bool] = None
    """If True, the server had to check in once to activate this license
    before it works offline. None if the server does not say."""

    machine_fingerprint: Optional[str] = None
    """The machine that the license is limited to, or None if it is not limited
    to one."""

    cognito_username: Optional[str] = None
    """The aotu.ai account that the license is for, or None."""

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
            license_version=d.get("license_version"),
            software_id=d.get("software_id"),
            activation_required=d.get("activation_required"),
            machine_fingerprint=d.get("machine_fingerprint"),
            cognito_username=d.get("cognito_username"),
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

    license_key_suffix: Optional[str] = None
    """The last 8 characters of the license key in use, to tell keys apart, or
    None if no valid license is loaded."""

    stops_at: Optional[str] = None
    """When analysis stops if no check-in with the licensing server succeeds
    before, as an estimate (UTC, ISO 8601 text), or None. Only for a license
    that has a plan, and only to show: the stop follows the time that the
    server has run."""

    def to_dict(self) -> dict:
        return {
            "state": self.state.value,
            "terms": self.terms.to_dict() if self.terms else None,
            "license_key_suffix": self.license_key_suffix,
            "stops_at": self.stops_at,
        }

    @staticmethod
    def from_dict(d: dict) -> "LicenseInfo":
        terms = None
        if d["terms"] is not None:
            terms = LicenseTerms.from_dict(d["terms"])

        return LicenseInfo(
            state=LicenseInfo.State(d["state"]),
            terms=terms,
            license_key_suffix=d.get("license_key_suffix"),
            stops_at=d.get("stops_at"),
        )


DATE_FORMAT = "%Y-%m-%d"
"""ISO 8601 date format used by the API"""
