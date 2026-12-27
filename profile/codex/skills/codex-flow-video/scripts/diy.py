"""Prepare the ten-shot DIY workflow offline and make a proof sheet from real PNGs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from prepare import line, prepare
from finish import positive, ffmpeg


def lines(items, low, high):
    if not isinstance(items, list) or not low <= len(items) <= high:
        raise ValueError(f"Expected {low}-{high} items")
    return [line(x) for x in items]


def make_plan(data, dest, existing):
    items = data["materials"]
    if not isinstance(items, list) or not items:
        raise ValueError("Provide materials")
    dimensions = []
    for item in items:
        qty = item["count"]
        if type(qty) is not int or qty < 1:
            raise ValueError("Use a positive material count")
        cm = item["cm"]
        if not isinstance(cm, list) or not 1 <= len(cm) <= 3:
            raise ValueError("Provide 1 to 3 dimensions in cm")
        size = " x ".join(str(positive(x, "cm")) for x in cm)
        dimensions.append(f"{qty} × {line(item['name'])}, {size} cm, {line(item['scale'])}")
    sizes = ("FIXED REAL-WORLD SIZES, identical in every shot: " + ". ".join(dimensions)
             + ". " + line(data["finished_size"]) + ". Only the camera distance changes. "
             "Nothing grows, shrinks or changes scale relative to the hands or other objects.")
    person, room, product = (line(data[k]) for k in ("person", "room", "assembly"))
    identity = ("Match the attached character sheet even in partial views: same skin tone, hand "
                "proportions, nails, jewelry or lack of it, clothing fabric, cuff position and sleeve "
                "length. Never transfer features across people. Keep cropped features outside the shot.")
    look = "Vertical 9:16 photorealistic craft photography. No text, logos or captions."
    def still(content):
        return line(f"{look} {content} {sizes}")
    refs = {
        "nhan-vat": still(f"Turnaround sheet of {person}. Front, 3/4, side, back and three facial "
                           "expressions, focused, pleasantly surprised and calm, plain ivory background."),
        "phong": still(f"{room}. Worktable with the unassembled materials. No people or body parts, "
                       "blank wall on the right."),
        "thanh-pham": still(f"{room}. Show just the finished piece. No people or body parts. {product}"),
        "co-chuan": still(f"{room}. Top down, all materials laid apart before assembly. One flat hand "
                          f"and wrist of {person} alongside for scale. {identity} No ruler or inset. "
                          "Keep all materials unobstructed. Only the hand and part of the forearm are visible."),
    }
    dependencies = {"nhan-vat": [], "phong": [], "thanh-pham": ["phong"],
                    "co-chuan": ["nhan-vat", "phong"]}
    speaking = data["audio"] == "voice"
    if data["audio"] not in ("music", "voice"):
        raise ValueError("Choose music or voice")
    dialogue = data.get("dialogue", {})
    if not isinstance(dialogue, dict) or set(dialogue) != ({"1", "10"} if speaking else set()):
        raise ValueError("Voice requires dialogue at 1 and 10 only. Music requires no dialogue")
    if speaking:
        character, language, style = (line(data[k]) for k in ("character", "language", "delivery"))
    shots = data["shots"]
    if not isinstance(shots, list) or len(shots) != 10:
        raise ValueError("Expected 10 shots")
    if sum(s["view"] in ("hands", "overhead") for s in shots) < 7:
        raise ValueError("Use at least 7 close or overhead shots")
    plan = dict(size=[1080, 1920], continuity=room, shots=[], budget=data.get("budget"),
                extra_credits=data.get("extra_credits"))
    frames, clips, table = [], [], []
    previous_hand = None
    for n, shot in enumerate(shots, 1):
        spoken = str(n) in dialogue
        view = shot["view"]
        camera = {"hands": "Close-up of hands", "overhead": "Top down", "medium": "Medium shot",
                  "wide": "Wide shot"}[view]
        face = view in ("medium", "wide")
        if spoken and not face:
            raise ValueError("Keep the speaking face visible")
        actions = ", then ".join(lines(shot["actions"], 3, 4))
        first, last = line(shot["start"]), line(shot["end"])
        image_refs = ["nhan-vat", "co-chuan", "phong"]
        if not face:
            image_refs.append("thanh-pham")
            if previous_hand:
                image_refs.append(previous_hand)
        frame = f"khung{n}"
        dependencies[frame] = image_refs
        if not face:
            previous_hand = frame
        subject = person if face else "Only the hands and visible forearms of " + person
        frames.append(still(f"{camera}. {subject}. {identity} {room}. {first}. Candid mid-task, eyes down if "
                            "visible, closed mouth, no smile. Show only the current stage of assembly."))
        row = dict(id=f"S{n:02}", mode="Ingredients" if spoken else "Frames",
                   refs=[character, frame] if spoken else [frame], seconds=shot.get("seconds", 6),
                   speed=1 if spoken else 2, action=actions, camera=camera, image_refs=image_refs,
                   unit_credits=shot.get("unit_credits", data.get("unit_credits")))
        expression = ("Only at the end allow a small closed-mouth smile at the finished piece."
                      if n == 10 else "Stay focused on the work, no smile or posing.")
        audio = "No speech or voiceover."
        if spoken:
            phrase = line(dialogue[str(n)])
            if len(phrase) > 120:
                raise ValueError("Shorten the sample dialogue")
            row.update(speaker=character, speech=phrase)
            audio = (f'Only {character} says verbatim in {language} within four seconds, {style}: '
                     f'"{phrase}" Natural lip sync, one brief glance up, no translation.')
        clips.append(line(f"Vertical 9:16. Animate this exact reference. {subject}. Keep skin tone, "
                          f"nails, wrist accessories and sleeve position unchanged. {room}. {camera}, "
                          f"nearly still. {first}. Hands work briskly without pausing: {actions}. "
                          f"End state: {last}. {expression} Real physics, five fingers per hand. Changes "
                          f"only at hand contact. No spontaneous growth or duplicates. {audio} "
                          f"Soft room tone and crisp {line(data['sound'])}. No music, text, logos or "
                          f"captions. {sizes}"))
        plan["shots"].append(row)
        table.append(f"| {n} | {view} | {first} → {last} | {', '.join(image_refs)} | "
                     f"{row['mode']} · {', '.join(row['refs'])} | {row['speed']}× |")
    status = prepare(plan, dest, existing_credits=existing, diy_prompts=clips)
    (dest / "anh").mkdir()
    (dest / "image-refs.json").write_text(json.dumps(dependencies, indent=2), encoding="utf-8")
    (dest / "diy.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")
    image_lines = list(refs.items()) + [(f"khung{i}", p) for i, p in enumerate(frames, 1)]
    images = "\n".join(p for _, p in image_lines)
    (dest / "anh.txt").write_text(images + "\n", encoding="utf8")
    script = [f"# {line(data['title'])}", "Dự án Flow · chưa liên kết", "## Mô hình", product,
              "## Đối chiếu nhân vật", person,
              "Gắn ảnh gốc ngay cả khi chỉ thấy tay. So da, móng, trang sức, độ xắn tay áo và bên trái/phải. "
              "Loại ảnh lệch, kiểm lại các khung phụ thuộc. Không đưa ảnh lỗi vào cảnh sau.",
              "## Tham chiếu cho bốn ảnh đầu",
              "\n".join(f"- {key} ← {', '.join(dependencies[key]) or 'tạo gốc'}" for key in refs),
              "## Vật liệu dùng trong phim", "\n".join("- " + d for d in dimensions), sizes,
              "## Mốc duyệt", "- [ ] Mô hình, nhân vật và âm thanh"]
    if speaking:
        script.append("- [ ] Preview giọng")
    script += ["- [ ] Bảng mười khung và dự toán"]
    if speaking:
        script += ["- [ ] Cảnh thử 1 đã nghe"]
    script += ["- [ ] Bản ghép cuối", "## Bảng cảnh",
               "| Cảnh | Góc | Trước → sau | Ảnh gắn khi tạo khung | Chế độ và nguồn video | Tốc độ |\n"
               "|---|---|---|---|---|---|\n" + "\n".join(table)]
    for key, prompt in image_lines + [(f"canh{i}", p) for i, p in enumerate(clips, 1)]:
        script += [f"### {key}", prompt]
    (dest / "kich-ban.md").write_text("\n\n".join(script) + "\n", encoding="utf8")
    return status


def board(dest, output):
    if output.suffix.lower() != ".jpg" or output.exists():
        raise ValueError("Choose a new JPG path")
    inputs, seen, graph = [], set(), []
    for i in range(10):
        p = dest / "anh" / f"khung{i+1}.png"
        digest = sha256(p.read_bytes()).digest()
        if digest in seen:
            raise ValueError(f"Duplicate frame: {p.name}")
        seen.add(digest)
        w, h = map(int, subprocess.check_output([
            "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
            "-of", "csv=p=0", str(p)]).split(b","))
        if abs(w / h - 9 / 16) > .01:
            raise ValueError(f"Expected vertical 9:16: {p.name}")
        inputs += ["-i", p]
        graph.append(f"[{i}:v]scale=270:480,setsar=1,format=yuv420p[v{i}]")
    graph.append("".join(f"[v{i}]" for i in range(10)) + "xstack=inputs=10:layout=" +
                 "|".join(f"{i%5*274}_{i//5*484}" for i in range(10)) + ":fill=black[out]")
    ffmpeg(*inputs, "-filter_complex", ";".join(graph), "-map", "[out]", "-frames:v", 1,
           "-q:v", 2, output)
    print("REVIEW 1-5 / 6-10")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    draft = commands.add_parser("plan")
    draft.add_argument("source", type=Path)
    draft.add_argument("folder", type=Path)
    draft.add_argument("--existing-credits", action="store_true")
    proof = commands.add_parser("board")
    proof.add_argument("folder", type=Path)
    proof.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.cmd == "plan":
            raise SystemExit(make_plan(json.loads(args.source.read_text(encoding="utf-8-sig")),
                                       args.folder, args.existing_credits))
        board(args.folder, args.output)
    except (KeyError, TypeError, ValueError, AttributeError, OSError, OverflowError,
            subprocess.CalledProcessError) as error:
        parser.error(str(error))
