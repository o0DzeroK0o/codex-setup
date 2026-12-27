"""Join local clips on a frame timeline, preserving synchronized dialogue."""
import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import subprocess
import tempfile


def probe(path):
    command = ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]
    info = json.loads(subprocess.check_output(command))
    streams = {s["codec_type"]: s for s in reversed(info["streams"])}
    video = streams.get("video")
    if not video:
        raise ValueError(f"No video in {path.name}")
    duration = float(video.get("duration") or info["format"]["duration"])
    return video, streams.get("audio"), duration


def positive(value, label, allow_zero=False):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0 or (not value and not allow_zero):
        raise ValueError(f"Invalid {label}")
    return value


class FrameClock:
    """Round cumulative boundaries so repeated half frames don't stretch the film."""

    def __init__(self, fps):
        self.fps = fps
        self.position = Fraction(0)

    def advance(self, end, speed=1, start=0):
        delta = (Fraction(str(end)) - Fraction(str(start))) * self.fps / Fraction(str(speed))
        before = round(self.position)
        self.position += delta
        frames = round(self.position) - before
        if frames < 1:
            raise ValueError("shorter than one frame")
        return before, frames


def ffmpeg(*args, cwd=None):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n", *map(str, args)], check=True, cwd=cwd)


def verify_mix(audio, length, fps):
    if not audio.is_file():
        raise ValueError("Soundtrack not found")
    seconds = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=duration",
        "-of", "default=nk=1:nw=1", str(audio.resolve())]))
    if not math.isfinite(seconds) or abs(seconds - length) > max(.05, 1 / fps):
        raise ValueError(f"Retime the mix or animation: audio {seconds}s vs video {length}s")


def settings(plan, output):
    w, h = plan["size"]
    fps = plan["fps"]
    if not all(type(n) is int and 16 <= n <= 8192 and n % 2 == 0 for n in (w, h)):
        raise ValueError("Use even output dimensions from 16 to 8192")
    if type(fps) is not int or not 1 <= fps <= 240:
        raise ValueError("Use 1-240 fps")
    if output.exists() or output.suffix.lower() != ".mp4":
        raise ValueError("Choose a new MP4 path")
    return w, h, fps


def render(timeline, output):
    plan = json.loads(timeline.read_text(encoding="utf-8-sig"))
    w, h, fps = settings(plan, output)
    if not isinstance(plan["shots"], list) or not plan["shots"]:
        raise ValueError("Expected a nonempty list of shots")
    inputs, graph, pairs = [], [], []
    clock = FrameClock(fps)
    for i, shot in enumerate(plan["shots"]):
        path = (timeline.parent / shot["file"]).resolve(strict=True)
        video, audio, length = probe(path)
        start = positive(shot.get("start", 0), "start", True)
        end = positive(shot.get("end", length), "end")
        speed = positive(shot.get("speed", 1), "speed")
        if not 0.5 <= speed <= 2 or not start < end <= length + 0.001:
            raise ValueError(f"{path.name}: invalid trim or speed")
        first, frames = clock.advance(end, speed, start)
        duration = frames / fps
        if type(shot.get("mute", False)) is not bool:
            raise ValueError(f"{path.name}: mute must be true or false")
        if "speaker" in shot and (not isinstance(shot["speaker"], str)
                                 or not shot["speaker"].strip() or not audio
                                 or speed != 1 or shot.get("mute")):
            raise ValueError(f"{path.name}: spoken shot needs original audio at 1x")
        total = first + frames
        inputs.extend(["-i", str(path)])
        graph.append(
            f"[{i}:v:0]setpts=PTS-STARTPTS,trim=start={start}:end={end},"
            f"setpts=(PTS-STARTPTS)/{speed},scale={w}:{h}:force_original_aspect_ratio=decrease:"
            f"force_divisible_by=2,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,"
            f"fps={fps},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={frames},"
            f"setpts=N/({fps}*TB),format=yuv420p[v{i}]"
        )
        if audio and not shot.get("mute"):
            offset = float(audio.get("start_time", 0)) - float(video.get("start_time", 0))
            source = (f"[{i}:a:0]asetpts=PTS-STARTPTS+({offset})/TB,aresample=48000:first_pts=0,"
                      f"atrim=start={start}:end={end},asetpts=PTS-STARTPTS,atempo={speed},apad")
        else:
            source = "anullsrc=r=48000:cl=stereo"
        graph.append(f"{source},aformat=channel_layouts=stereo,atrim=duration={duration},asetpts=N/SR/TB[a{i}]")
        pairs.append(f"[v{i}][a{i}]")
    graph.append("".join(pairs) + f"concat=n={len(pairs)}:v=1:a=1[v][a]")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        result = Path(tmp) / "check.mp4"
        ffmpeg(*inputs, "-filter_complex", ";".join(graph), "-map", "[v]", "-map", "[a]",
               "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-r", fps,
               "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", result)
        check(result, w, h, fps, total)
        result.rename(output)
    print(f"OK {w}x{h} {fps}fps {total} frames {total / fps:.3f}s")


def check(path, w, h, fps, frames):
    v, a, length = probe(path)
    if ((v["width"], v["height"]) != (w, h) or int(v["nb_frames"]) != frames
            or Fraction(v["avg_frame_rate"]) != fps or not a
            or abs(length - float(a["duration"])) > max(1 / fps, 0.04)):
        raise ValueError("Output failed timing or stream checks")
    ffmpeg("-xerror", "-i", path, "-f", "null", "-")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("timeline", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        render(args.timeline, args.output)
    except (KeyError, TypeError, ValueError, OSError, OverflowError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
