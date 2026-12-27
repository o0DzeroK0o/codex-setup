"""Create an offline Flow Tool specification and acceptance checklist."""
import argparse
import json
from pathlib import Path

from prepare import line


def group(items):
    if not isinstance(items, list) or not items:
        raise ValueError("Expected a nonempty list")
    return "\n".join(f"{i}. {line(item)}" for i, item in enumerate(items, 1))


def write_tool(data, dest):
    name = line(data["name"])
    fields = [
        ("Mục tiêu", line(data["goal"])),
        ("Đầu vào", group(data["inputs"])),
        ("Các bước", group(data["steps"])),
        ("Đầu ra", line(data["output"])),
        ("Giới hạn", group(data["limits"])),
        ("Chi tiết cần giữ", group(data["keep"])),
    ]
    prompt = "\n\n".join([f'Tạo Tool “{name}”.'] + [f"{key}\n{value}" for key, value in fields] + [
        "Chỉ lập phương án để người dùng duyệt. Không tự tạo ảnh, video, gửi dữ liệu hoặc chia sẻ Tool."
    ])
    tests = data["tests"]
    if not isinstance(tests, list) or not tests:
        raise ValueError("Provide at least one test")
    checks = [f"# Kiểm thử {name}", "Ghi phiên bản Tool, ngày thử và chi phí thực nếu có."]
    for i, test in enumerate(tests, 1):
        checks.extend([f"## Ca {i}", f"- Thao tác — {line(test['input'])}",
                       f"- Mong đợi — {line(test['expect'])}", "- Quan sát — ",
                       "- Điều chỉnh — ", "- [ ] Đạt khi mở lại"])
    dest.mkdir(parents=True, exist_ok=False)
    (dest / "tool.txt").write_text(prompt + "\n", encoding="utf-8")
    (dest / "kiem-thu.md").write_text("\n\n".join(checks) + "\n", encoding="utf-8")
    print(f"DRAFT sections={len(fields)} tests={len(tests)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    try:
        write_tool(json.loads(args.spec.read_text(encoding="utf-8-sig")), args.dest)
    except (KeyError, TypeError, ValueError, OSError) as exc:
        parser.error(str(exc))
