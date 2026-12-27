"""Make a local Google Flow shot pack. No connection or credit spend."""
import argparse
import csv
from decimal import Decimal
import json
from pathlib import Path
import re
import sys

if not Path(__file__).with_name("finish.py").is_file():
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "common/scripts"))
from finish import FrameClock, positive


def line(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Expected nonempty text")
    return " ".join(value.split())


def credits(value):
    if value is None:
        return None
    positive(value, "credits", True)
    return Decimal(str(value))


def actor_refs(plan, shot, refs):
    cast = plan.get("cast")
    if cast is None and "visible" not in shot:
        return [], ""
    visible = shot.get("visible")
    if not isinstance(cast, dict) or not isinstance(visible, dict):
        raise ValueError("Declare cast and visible for every shot, including {} for empty views")
    if visible and shot["mode"] == "Text":
        raise ValueError("Use a reference for visible people, including isolated body parts")
    anchors, notes = [], []
    for owner, part in visible.items():
        if owner not in cast:
            raise ValueError(f"Unknown actor: {owner}")
        actor = cast[owner]
        anchor = line(actor["reference"])
        if anchor in anchors or (shot["mode"] == "Ingredients" and anchor not in refs):
            raise ValueError(f"Missing or ambiguous actor reference for {owner}")
        anchors.append(anchor)
        notes.append(f"{line(owner)} ({line(part)}): {line(actor['details'])}.")
    return anchors, " ".join(notes)


def prepare(plan, dest, *, existing_credits=False, diy_prompts=None):
    size = plan["size"]
    if (size not in ([1080, 1920], [1920, 1080], [1080, 1080])
            or any(type(n) is not int for n in size)):
        raise ValueError("Choose 1080x1920, 1920x1080 or 1080x1080 for this preset")
    if not isinstance(plan["shots"], list) or not plan["shots"]:
        raise ValueError("Expected a nonempty list of shots")
    aspect = "9:16" if size[0] < size[1] else "16:9" if size[0] > size[1] else "1:1"
    timeline = {"size": size, "fps": 30, "shots": []}
    total = credits(plan.get("extra_credits"))
    budget = credits(plan.get("budget"))
    prompts, rows, seen = [], [], set()
    clock = FrameClock(timeline["fps"])
    for shot in plan["shots"]:
        key = shot["id"]
        if not re.fullmatch(r"S[0-9]{2,4}", key) or key in seen:
            raise ValueError("Use unique shot IDs such as S01")
        seen.add(key)
        mode = shot["mode"]
        refs = shot.get("refs", [])
        if not isinstance(refs, list) or mode not in ("Frames", "Ingredients", "Text"):
            raise ValueError(f"{key}: use Frames, Ingredients or Text with a list of refs")
        if (mode == "Frames" and len(refs) not in (1, 2) or mode == "Ingredients" and not refs
                or mode == "Text" and refs):
            raise ValueError(f"{key}: references do not match mode")
        refs = [line(ref) for ref in refs]
        anchors, identity = actor_refs(plan, shot, refs)
        length = positive(shot["seconds"], "seconds")
        speed = positive(shot.get("speed", 1), "speed")
        if not 0.5 <= speed <= 2:
            raise ValueError(f"{key}: speed outside 0.5 to 2")
        frame, frames = clock.advance(length, speed)
        count = shot.get("variants", 1)
        if type(count) is not int or count < 1:
            raise ValueError(f"{key}: invalid variants")
        price = credits(shot.get("unit_credits"))
        cost = None if price is None else price * count
        total = total + cost if total is not None and cost is not None else None
        cut = {"file": f"clips/{key}.mp4", "speed": speed}
        prompt = f"{aspect}, {length}s. {line(plan['continuity'])} {line(shot['action'])} {line(shot['camera'])}"
        if identity:
            prompt += " " + identity + " Keep each detail with its owner, even outside a face shot."
        if ("speaker" in shot) != ("speech" in shot):
            raise ValueError(f"{key}: speaker and speech must be supplied together")
        if "speaker" in shot:
            if speed != 1:
                raise ValueError(f"{key}: keep dialogue at 1x")
            cut["speaker"] = line(shot["speaker"])
            text = line(shot["speech"])
            prompt += (f' Chỉ {cut["speaker"]} nói nguyên văn bằng tiếng Việt “{text}”.'
                       ' Không dịch. Người nghe khép miệng.')
        else:
            prompt += " Không thoại."
        prompt += " " + line(shot.get("sound", "Tiếng hiện trường, không nhạc, không chữ."))
        if diy_prompts is not None:
            cut["file"] = f"clips/canh{len(rows) + 1}.mp4"
            prompt = line(diy_prompts[len(rows)])
        prompts.append(prompt)
        rows.append({"id": key, "mode": mode, "refs": refs, "variants": count,
                     "image_refs": shot["image_refs"] if diy_prompts is not None else anchors,
                     "source_seconds": length, "start_frame": frame, "frames": frames,
                     "credits": str(cost) if cost is not None else None, "prompt": prompt})
        timeline["shots"].append(cut)
    status = ("UNKNOWN" if total is None else "NO_BUDGET" if budget is None else
              "OVER_BUDGET" if total > budget else "WITHIN_ESTIMATE")
    # A CLI preference changes the draft exit code, never the price or permission to run a job.
    if existing_credits and budget is None and total is not None:
        status = "ESTIMATE_ONLY"
    report = {"estimated_credits": str(total) if total is not None else None,
              "budget": str(budget) if budget is not None else None, "status": status,
              "estimated_frames": frame + frames, "fps": timeline["fps"], "shots": rows}
    dest.mkdir(parents=True, exist_ok=False)
    (dest / "clips").mkdir()
    for name, data in (("queue", report), ("timeline", timeline)):
        (dest / (name + ".json")).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    (dest / "prompts.txt").write_text("\n".join(prompts) + "\n", encoding="utf-8")
    with (dest / "log.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        csv.writer(stream).writerow(["Ngày", "Dự án", "ID", "Lỗi", "Giả thuyết", "Một thay đổi",
                                     "Model và độ phân giải", "Credit thực", "Kết quả", "Đạt", "Prompt đã dùng"])
    print(f"{status} credits={total if total is not None else '?'} shots={len(rows)}")
    if status == "WITHIN_ESTIMATE" or (existing_credits and budget is None):
        return 0
    return 2


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--existing-credits", action="store_true",
                        help="Draft without a numeric ceiling when already authorized. No online action.")
    args = parser.parse_args()
    try:
        raise SystemExit(prepare(json.loads(args.plan.read_text(encoding="utf-8-sig")), args.dest, existing_credits=args.existing_credits))
    except (KeyError, TypeError, ValueError, OSError, OverflowError) as exc:
        parser.error(str(exc))
