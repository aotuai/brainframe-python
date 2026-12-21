from typing import Optional
from enum import Enum

from dataclasses import dataclass, field

from .base_codecs import Codec


@dataclass
class StreamConfiguration(Codec):
    """Describes a video stream that BrainFrame may connect to and analyze.
    """

    class ConnType(Enum):
        IP_CAMERA = "ip_camera"
        """A network camera that uses RTSP or HTTP"""
        WEBCAM = "webcam"
        """A webcam (usually USB)"""
        FILE = "file"
        """An uploaded video file"""

        @classmethod
        def values(cls):
            return [v.value for v in cls]

    name: str
    """The human-readable name of the video stream"""

    premises_id: Optional[int]
    """The ID of the premises that this stream is a part of, or None if
    this stream is not part of a premises
    """

    connection_type: ConnType
    """The type of stream this configuration is describing"""

    connection_options: dict
    """Contains configuration describing how this stream can be connected
    to. The contents of this dict will depend on the connection type.

    ConnType.IP_CAMERA:
        ``url``: The URL of the IP camera to connect to

        ``pipeline`` (optional): A custom GStreamer pipeline to connect to
        the IP camera with

    ConnType.FILE:
        ``storage_id``: The storage ID of the video file to stream

        ``transcode`` (optional): If True, the video file will be
        transcoded before being streamed. By default, this value is True.

        ``pipeline`` (optional): A custom GStreamer pipeline to connect to
        the hosted stream of this video file with

    ConnType.WEBCAM:
        ``device_id``: The Video4Linux device ID of the webcam
    """

    runtime_options: dict
    """Key-value pairs of configuration information that changes the
    runtime behavior of the video stream from its defaults
    """

    metadata: dict = field(default_factory=dict)
    """Key-value pairs containing some custom user-defined set of data to
    further describe the stream
    """

    id: Optional[int] = None
    """The unique ID of this stream"""

    def to_dict(self):
        d = dict(self.__dict__)
        d["connection_type"] = self.connection_type.value
        return d

    @staticmethod
    def from_dict(d):
        connection_t = StreamConfiguration.ConnType(d["connection_type"])
        return StreamConfiguration(name=d["name"],
                                   id=d["id"],
                                   connection_type=connection_t,
                                   connection_options=d["connection_options"],
                                   runtime_options=d["runtime_options"],
                                   metadata=d["metadata"],
                                   premises_id=d["premises_id"])


@dataclass
class VideoTrack(Codec):
    """The video of a stream that BrainFrame is receiving, as seen at this
    moment."""

    width: int
    """The width of the latest frame, in pixels"""

    height: int
    """The height of the latest frame, in pixels"""

    timestamp: float
    """The time of the latest frame, in seconds since the Unix epoch"""

    url: str
    """The URL that a client can connect to, to receive the video of this
    stream. The server has already put the host that the request used into
    it."""

    analysis_state: bool
    """True if the stream is being analyzed"""

    def to_dict(self) -> dict:
        return dict(self.__dict__)

    @staticmethod
    def from_dict(d: dict) -> "VideoTrack":
        return VideoTrack(
            width=d["width"],
            height=d["height"],
            timestamp=d["timestamp"],
            url=d["url"],
            analysis_state=d["analysis_state"],
        )


@dataclass
class ExtendedStreamConfiguration(Codec):
    """A stream configuration together with the state of its video. This is
    what a viewer needs to show a stream."""

    stream_configuration: StreamConfiguration
    """The configuration of the stream"""

    video_track: Optional[VideoTrack]
    """The video of the stream, or None if BrainFrame has no frame of it yet
    (it is not analyzed, or it is still connecting)"""

    def to_dict(self) -> dict:
        d = self.stream_configuration.to_dict()
        d["video_track"] = (
            self.video_track.to_dict() if self.video_track else None)
        return d

    @staticmethod
    def from_dict(d: dict) -> "ExtendedStreamConfiguration":
        video_track = d.get("video_track")
        return ExtendedStreamConfiguration(
            stream_configuration=StreamConfiguration.from_dict(d),
            video_track=VideoTrack.from_dict(video_track)
            if video_track else None,
        )
