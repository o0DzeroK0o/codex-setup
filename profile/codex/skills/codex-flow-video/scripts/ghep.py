"""Cut a DIY episode, keep dialogue at 1x, mix optional music and check the export."""
import argparse
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from finish import check, ffmpeg, FrameClock, positive, probe, render


def parse_map(values, interval=False):
    result = {}
    for text in values:
        key, value = text.split("=", 1)
        number = int(key)
        if number in result or not 1 <= number <= 10:
            raise ValueError("Use each shot number 1-10 once per option")
        if interval:
            start, end = map(float, value.split("-", 1))
            result[number] = (positive(start, "start", True), positive(end, "end"))
        else:
            result[number] = positive(float(value), "speed")
    return result


def mix(source, path, music, duration, speech):
    args = ["-i", source]
    graph = "[0:a]anull[mix]"
    if music:
        args.extend(["-stream_loop", "-1", "-i", music.resolve(strict=True)])
        fade = min(duration, 1.2)
        gain = "0.32"
        if speech:
            spans = "+".join(f"between(t,{a},{b})" for a, b in speech)
            gain = f"if({spans},0.08,0.32)"
        graph = (f"[1:a]aresample=48000,atrim=duration={duration},asetpts=PTS-STARTPTS,"
                 f"volume='{gain}':eval=frame,afade=t=out:st={duration-fade}:d={fade}[bed];"
                 "[0:a][bed]amix=inputs=2:duration=first:normalize=0[mix]")
    target = "loudnorm=I=-14:TP=-1.5:LRA=11"
    measure = graph + ";[mix]" + target + ":print_format=json[measure]"
    log = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", *args, "-filter_complex",
                          measure, "-map", "[measure]", "-f", "null", "-"],
                         stderr=subprocess.PIPE, check=True).stderr.decode(errors="replace")
    measured = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    params = {"measured_I": "input_i", "measured_TP": "input_tp", "measured_LRA": "input_lra",
              "measured_thresh": "input_thresh", "offset": "target_offset"}
    if not all(math.isfinite(float(measured[k])) for k in params.values()):
        raise ValueError("Unmeasurable audio. Check silence or supply an audible track.")
    norm = target + ":linear=true" + "".join(f":{k}={measured[v]}" for k, v in params.items())
    graph += f";[mix]{norm},aresample=48000,apad,atrim=duration={duration}[a]"
    ffmpeg(*args, "-filter_complex", graph, "-map", "0:v:0", "-map", "[a]", "-c:v", "copy",
           "-c:a", "aac", "-b:a", "256k", "-ar", 48000, "-movflags", "+faststart", path)


def join(a):
    folder = a.folder.resolve(strict=True)
    output = folder / a.out
    if output.exists() or output.suffix.lower() != ".mp4" or output.resolve().parent != folder:
        raise ValueError("Choose a new MP4 filename inside the episode folder")
    paths = [folder / "clips" / f"canh{i}.mp4" for i in range(1, 11)]
    missing = [p.name for p in paths if not p.is_file()]
    if missing:
        raise ValueError("Missing: " + ", ".join(missing))
    cuts, speeds = parse_map(a.cat, True), parse_map(a.speed_canh)
    speakers = set(a.noi)
    plan = folder / "diy.json"
    if plan.exists():
        spec = json.loads(plan.read_text(encoding="utf-8-sig"))
        if spec["audio"] == "voice":
            speakers.update((1, 10))
        elif speakers:
            raise ValueError("Dialogue conflicts with the music-only plan")
        elif not a.nhac:
            raise ValueError("The music-only plan requires --nhac")
    if speakers - {1, 10}:
        raise ValueError("Only shots 1 and 10 can speak")
    timeline = {"size": [1080, 1920], "fps": 30, "shots": []}
    clock = FrameClock(30)
    speech = []
    for n, path in enumerate(paths, 1):
        _, audio, length = probe(path)
        start, end = cuts.get(n, (0, length))
        speed = speeds.get(n, 1 if n in speakers else a.speed)
        if not 0.5 <= speed <= 2 or not start < end <= length + .001:
            raise ValueError(f"Invalid trim or speed for {n}")
        first, count = clock.advance(end, speed, start)
        shot = dict(file=str(path), start=start, end=end, speed=speed)
        if n in speakers:
            if speed != 1 or not audio:
                raise ValueError(f"Spoken shot {n} needs original audio at 1x")
            shot["speaker"] = "Character"
            speech.append((first / 30, (first + count) / 30))
        timeline["shots"].append(shot)
    frames = first + count
    saved = output.with_suffix(".timeline.json")
    if saved.exists():
        raise ValueError("Choose a new timeline filename")
    with TemporaryDirectory(dir=folder) as tmp:
        project = Path(tmp) / "timeline.json"
        project.write_text(json.dumps(timeline), encoding="utf-8")
        raw = Path(tmp) / "cut.mp4"
        render(project, raw)
        result = Path(tmp) / "mix.mp4"
        mix(raw, result, a.nhac, frames / 30, speech)
        check(result, 1080, 1920, 30, frames)
        for shot in timeline["shots"]:
            shot["file"] = Path(shot["file"]).relative_to(folder).as_posix()
        timeline["music"] = a.nhac.name if a.nhac else None
        timeline["target_lufs"] = -14
        with saved.open("x", encoding="utf-8") as stream:
            json.dump(timeline, stream, indent=2, ensure_ascii=False)
        result.rename(output)
    print(f"DIY {output.name} {frames} frames {frames / 30:.3f}s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--nhac", type=Path, help="Music you have permission to use")
    parser.add_argument("--noi", action="append", type=int, default=[], help="Spoken shot (1 or 10)")
    parser.add_argument("--cat", action="append", default=[], help="Source trim, e.g. 6=0.2-4.0")
    parser.add_argument("--speed", type=float, default=2)
    parser.add_argument("--speed-canh", action="append", default=[], help="Per-shot speed, e.g. 5=1.3")
    parser.add_argument("--out", default="final.mp4")
    try:
        join(parser.parse_args())
    except (ValueError, KeyError, TypeError, OSError, OverflowError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
