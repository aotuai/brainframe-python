import base64
import json
import re
import uuid
from typing import Any, Dict, Iterator, List, Optional, Tuple

from brainframe.api import bf_errors
from brainframe.api.bf_codecs import ExtendedStreamConfiguration
from .base_stub import BaseStub, DEFAULT_TIMEOUT

_CONTENT_LENGTH = re.compile(rb"content-length:\s*(\d+)", re.IGNORECASE)

_METADATA_DELIMITER = b"\t~@~#~$~\t"
"""Between the detections and the picture in a packet of the detection
frames"""

_DATA_URL_PREFIX = b"data:image/jpeg;base64,"


class MediaStubMixIn(BaseStub):
    """Provides stubs to call the APIs that give the pictures of a stream: the
    streams with the state of their video, a single picture, a live stream of
    pictures, and a live stream of pictures with the detections that belong to
    each. The web client uses them for its media modes.
    """

    def get_extended_stream_configurations(
            self, timeout=DEFAULT_TIMEOUT) \
            -> List[ExtendedStreamConfiguration]:
        """Gets all stream configurations together with the state of their
        video.

        :param timeout: The timeout to use for this request
        :return: The stream configurations, each with its video track
        """
        req = "/api/extended/streams"

        configs, _ = self._get_json(req, timeout)
        return [ExtendedStreamConfiguration.from_dict(c) for c in configs]

    def get_extended_stream_configuration(
            self, stream_id: int, timeout=DEFAULT_TIMEOUT) \
            -> ExtendedStreamConfiguration:
        """Gets a stream configuration together with the state of its video.

        :param stream_id: The ID of the stream
        :param timeout: The timeout to use for this request
        :return: The stream configuration with its video track
        :raises StreamConfigNotFoundError: There is no such stream
        """
        req = f"/api/extended/streams/{stream_id}"

        config, _ = self._get_json(req, timeout)
        return ExtendedStreamConfiguration.from_dict(config)

    def get_frame_image(self, stream_id: int, timestamp: float = 0,
                        timeout=DEFAULT_TIMEOUT) -> bytes:
        """Gets one frame of a stream as a JPEG picture. This is what the web
        client shows in its JPEG Static Picture mode.

        :param stream_id: The ID of the stream
        :param timestamp: 0 (the default) gives the latest frame of a stream
            that is being analyzed. The server caches analyzed frames for
            about 15 seconds under their exact timestamp, so another value
            only finds a frame when it matches that timestamp exactly (a whole
            number); otherwise the latest frame is given.
        :param timeout: The timeout to use for this request
        :return: The JPEG picture
        :raises UnknownError: The server has no frame of this stream (it is not
            being analyzed)
        """
        req = f"/api/images/download/{stream_id}"
        params = {"timestamp": str(int(timestamp))}

        resp = self._get(req, timeout, params=params)
        return resp.content

    def get_video_snapshot(self, storage_id: int, timestamp: float,
                           timeout=DEFAULT_TIMEOUT) -> bytes:
        """Gets one picture out of a video file that was uploaded to storage,
        for example to choose where to draw a zone.

        :param storage_id: The storage ID of the video file
        :param timestamp: The time in the video, in seconds from its start
        :param timeout: The timeout to use for this request
        :return: The picture, as a JPEG
        :raises UnknownError: The file is missing or expired, or the timestamp
            is not valid. Its ``status_code`` is the code that the server gave.
        """
        req = "/api/images/snip"
        data = {"storage_id": storage_id, "timestamp": timestamp}

        result = self._post_json(req, timeout, json.dumps(data))
        if result.get("resp_code", 200) != 200 or "image" not in result:
            raise bf_errors.UnknownError(
                result.get("resp_msg", "The server gave no picture"),
                status_code=result.get("resp_code"))
        return base64.b64decode(result["image"])

    def play_mjpeg(self, stream_id: int, fps: Optional[float] = None,
                   zoom_factor: Optional[float] = None, timeout=None) \
            -> Iterator[bytes]:
        """Plays the live pictures of a stream, as the web client does in its
        MJPEG Sync Video mode. Each picture is a frame that was analyzed, so
        it can be matched with the results of the same moment.

        The iterator gives JPEG pictures until it is closed (call its
        ``close()``, or leave a ``for`` loop with ``break``), and then stops
        the stream at the server.

        :param stream_id: The ID of the stream
        :param fps: The most pictures per second, or None for the server's
            default (25)
        :param zoom_factor: A number above 0 and below 1 makes the pictures
            smaller by that factor. None gives the server's default (0.5, half
            the size), and 1.0 gives the full size.
        :param timeout: The timeout for the connection. By default there is
            none, since the stream is ongoing.
        :return: An iterator of JPEG pictures
        """
        req = f"/api/play/mjpeg/{stream_id}"
        params = {}
        if fps is not None:
            params["fps"] = str(fps)
        if zoom_factor is not None:
            params["zoom_factor"] = str(zoom_factor)

        def pictures(resp) -> Iterator[bytes]:
            buffer = b""
            for chunk in resp.iter_content(chunk_size=65536):
                buffer += chunk
                while True:
                    header_end = buffer.find(b"\r\n\r\n")
                    if header_end < 0:
                        break
                    match = _CONTENT_LENGTH.search(buffer[:header_end])
                    if match is None:
                        # Not a picture part: skip the header
                        buffer = buffer[header_end + 4:]
                        continue
                    start = header_end + 4
                    end = start + int(match.group(1))
                    if len(buffer) < end:
                        break
                    yield buffer[start:end]
                    buffer = buffer[end:]

        return self._play(req, params, timeout, pictures)

    def play_detection_frames(self, stream_id: int,
                              fps: Optional[float] = None, timeout=None) \
            -> Iterator[Tuple[Dict[str, Any], bytes]]:
        """Plays the live pictures of a stream together with the detections
        of each picture, as the web client does to draw the results in sync
        with the video.

        The iterator gives a tuple for each frame that was analyzed, until it
        is closed (call its ``close()``, or leave a ``for`` loop with
        ``break``), and then stops the stream at the server.

        :param stream_id: The ID of the stream
        :param fps: The most frames per second, or None for the server's
            default (25)
        :param timeout: The timeout for the connection. By default there is
            none, since the stream is ongoing.
        :return: An iterator of tuples of the detections and the JPEG picture.
            The detections are the JSON that the server made for the frame:
            ``stream_id``, ``timestamp`` and ``detections``, a list in which
            each has ``data`` (class name, coordinates, track ID, identity ID
            and attributes) and ``extra_data``.
        """
        req = f"/api/play/det/frames/{stream_id}"
        params = {}
        if fps is not None:
            params["fps"] = str(fps)

        def frames(resp) -> Iterator[Tuple[Dict[str, Any], bytes]]:
            for packet in resp.iter_lines(delimiter=b"\r\n"):
                if not packet:
                    continue
                detections, _, picture = packet.partition(
                    _METADATA_DELIMITER)
                if picture.startswith(_DATA_URL_PREFIX):
                    picture = picture[len(_DATA_URL_PREFIX):]
                yield json.loads(detections), base64.b64decode(picture)

        return self._play(req, params, timeout, frames)

    def _play(self, req, params, timeout, read):
        """Opens a play stream with its own session and player IDs, reads it
        with ``read(response)``, and stops it at the server when the iterator
        ends or is closed."""
        params = dict(params)
        params["g_id"] = uuid.uuid4().hex
        params["p_id"] = uuid.uuid4().hex

        def iterator():
            resp = self._get(req, timeout, params=params)
            try:
                for item in read(resp):
                    yield item
            finally:
                resp.close()
                try:
                    self._delete(req, DEFAULT_TIMEOUT, params={
                        "g_id": params["g_id"], "p_id": params["p_id"]})
                except bf_errors.BaseAPIError:
                    # The stream is gone when the connection is, the server
                    # frees it by itself
                    pass

        return iterator()
