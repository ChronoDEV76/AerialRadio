"""Private, offline renders for the 8 Hz preview. No network or Kodi access."""
import csv
import hashlib
from pathlib import Path
import sys

# Inclusive start, exclusive end in source seconds, source frames per two images.
# Match the Pi trial cadence (3/2 or 3 frames per image).
CUTS = {"1": (12, 28, 3), "2": (0, 22, 6), "17": (0, 30, 6), "19": (30, 49, 6)}


def selection():
    with Path(__file__).with_name("curation-v6.csv").open() as f:
        rows = {r["id"]: r for r in csv.DictReader(f) if r["decision"] == "REVIEW"}
    if rows.keys() != CUTS.keys():
        raise ValueError("Check screening decisions")
    return rows


def frames(key, fps):
    start, end, step = CUTS[key]
    return range(start * fps, end * fps), step


def chosen(index, step):
    return index % 3 == 2 or (step == 3 and index % 3 == 1)


def render(key, row, source, dest):
    import gi
    gi.require_version("Gst", "1.0")
    from gi.repository import Gst as g
    g.init(None)
    with source.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != row["sha256"]:
            raise ValueError("Source mismatch")
    span, step = frames(key, int(row["fps"].split("/")[0]))
    reader = g.parse_launch("filesrc name=input ! qtdemux name=d d.video_0 ! h264parse ! avdec_h264 max-threads=4 ! video/x-raw,format=I420 ! appsink name=s sync=false max-buffers=3")
    reader.get_by_name("input").set_property("location", str(source))
    sink = reader.get_by_name("s")
    writer = g.parse_launch("appsrc name=a block=true format=time caps=video/x-raw,format=I420,width=1920,height=1080,framerate=8/1 ! videoscale ! video/x-raw,width=1280,height=720 ! x264enc speed-preset=veryfast threads=3 pass=qual quantizer=17 key-int-max=16 bframes=0 ! h264parse ! mp4mux faststart=true ! filesink name=output")
    app = writer.get_by_name("a")
    dest.touch(exist_ok=False)
    writer.get_by_name("output").set_property("location", str(dest))
    n = 0
    try:
        reader.set_state(g.State.PLAYING)
        writer.set_state(g.State.PLAYING)
        for i in range(span.stop):
            sample = sink.emit("try-pull-sample", 10*g.SECOND)
            if not sample:
                raise RuntimeError(f"Decode stopped at {i}")
            if i not in span or not chosen(i-span.start, step):
                continue
            b = sample.get_buffer().copy_deep()
            b.duration = g.SECOND // 8
            b.pts = b.dts = n*b.duration
            if app.emit("push-buffer", b) != g.FlowReturn.OK:
                raise RuntimeError("Encoder failed")
            n += 1
        app.emit("end-of-stream")
        msg = writer.get_bus().timed_pop_filtered(30*g.SECOND, g.MessageType.ERROR | g.MessageType.EOS)
        if not msg or msg.type != g.MessageType.EOS:
            raise RuntimeError("Incomplete render")
    finally:
        reader.set_state(g.State.NULL)
        writer.set_state(g.State.NULL)
    print(key, n, n/8, dest.stat().st_size, flush=True)


if __name__ == "__main__":
    for key, row in selection().items():
        render(key, row, Path(sys.argv[1])/f"{key}.mp4", Path(sys.argv[2])/f"{key}.mp4")
