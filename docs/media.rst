Media
=====

These APIs give the pictures of a stream. BrainFrame's web client uses them for
its media modes: JPEG pictures that are loaded when asked for, live MJPEG
pictures that are in sync with the results, and, with the detections of each
picture, a view that draws the results over the video. (The third mode of the
web client, HLS, is a video relay of the web client's own server and is not
part of this API.)

API Methods
-----------

.. automethod:: brainframe.api.BrainFrameAPI.get_extended_stream_configurations

.. automethod:: brainframe.api.BrainFrameAPI.get_extended_stream_configuration

.. automethod:: brainframe.api.BrainFrameAPI.get_frame_image

.. automethod:: brainframe.api.BrainFrameAPI.get_video_snapshot

.. automethod:: brainframe.api.BrainFrameAPI.play_mjpeg

.. automethod:: brainframe.api.BrainFrameAPI.play_detection_frames

Example
-------

.. code-block:: python

    from brainframe.api import BrainFrameAPI

    api = BrainFrameAPI("http://localhost")

    # Save a picture of the latest frame of stream 1
    with open("latest.jpg", "wb") as picture_file:
        picture_file.write(api.get_frame_image(1))

    # Save the next ten live pictures, in sync with the analysis
    for number, picture in enumerate(api.play_mjpeg(1, fps=5)):
        with open(f"frame_{number}.jpg", "wb") as picture_file:
            picture_file.write(picture)
        if number == 9:
            break

Data Structures
---------------

.. autoclass:: brainframe.api.bf_codecs.config_codecs.VideoTrack
   :members:

.. autoclass:: brainframe.api.bf_codecs.config_codecs.ExtendedStreamConfiguration
   :members:
