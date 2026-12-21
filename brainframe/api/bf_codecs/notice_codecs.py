from dataclasses import dataclass
from typing import Dict, Optional

from .base_codecs import Codec


@dataclass
class Notice(Codec):
    """A notice for the people who run this BrainFrame installation: from the
    licensing server, or made by the server from the state of its license (it
    expires, it expired, it is not valid)."""

    id: str
    """Tells the notice apart from the others."""

    severity: str
    """How serious the notice is, for example "info", "warning" or
    "critical"."""

    title: Dict[str, str]
    """The title, by language code ("en" and "zh")."""

    text: Dict[str, str]
    """The text, by language code ("en" and "zh")."""

    link: Optional[str]
    """A link that the notice points to, or None."""

    start: Optional[str]
    """When the notice starts to show (UTC, ISO 8601 text), or None."""

    end: Optional[str]
    """When the notice stops to show (UTC, ISO 8601 text), or None."""

    source: str
    """Where the notice comes from: "server" (the licensing server) or "local"
    (made by BrainFrame from the state of its license)."""

    def to_dict(self) -> dict:
        return dict(self.__dict__)

    @staticmethod
    def from_dict(d: dict) -> "Notice":
        return Notice(
            id=d["id"],
            severity=d["severity"],
            title=d["title"],
            text=d["text"],
            link=d.get("link"),
            start=d.get("start"),
            end=d.get("end"),
            source=d["source"],
        )
