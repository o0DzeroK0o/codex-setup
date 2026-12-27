"""Tính chỉ số từ số lượt đã tổng hợp theo bài. Chỉ đọc tệp JSON cục bộ."""
import json
import math
from decimal import Decimal, DecimalException
from fractions import Fraction
import sys
from pathlib import Path

def require(ok, message):
    if not ok:
        raise ValueError(message)

def clean_obj(pairs):
    obj = {}
    for k, v in pairs:
        require(k not in obj, f"Trùng khóa {k}")
        obj[k] = v
    return obj

def ratio(num, den):
    return round(num / den, 6) if den else None

def number(n):
    if type(n) is Decimal:
        return n.is_finite() and n >= 0 and -1000 <= n.as_tuple().exponent <= 1000 and n.adjusted() <= 307
    return type(n) is int and 0 <= n < 10**308 or type(n) is float and math.isfinite(n) and n >= 0

def exact(n):
    return Fraction(str(n)) if type(n) is float else Fraction(n)

def shown(price):
    value = float(round(price, 6))
    require(math.isfinite(value), "Chi phí vượt phạm vi hiển thị")
    return value

def count(n):
    return type(n) is int and n >= 0

def labels(items):
    return (isinstance(items, list) and all(isinstance(x, str) and x.strip() for x in items)
            and len(items) == len(set(items)))

def score(data):
    require(isinstance(data, dict), "Cần một đối tượng JSON")
    tasks, repeats, mandatory = [data.get(k) for k in ('tasks', 'repeats', 'mandatory')]
    require(labels(tasks) and tasks and labels(mandatory) and set(mandatory) <= set(tasks), "Danh sách bài không hợp lệ")
    require(count(repeats) and repeats > 0, "Số lần lặp phải là số nguyên dương")
    require(isinstance(data.get('unit'), str) and data['unit'].strip(), "Thiếu đơn vị chi phí")
    cap = data.get('max_cost_per_pass')
    require(cap is None or number(cap), "Trần chi phí không hợp lệ")
    configs = data.get('configs')
    require(isinstance(configs, dict) and configs, "Chưa có cấu hình")
    result = {}
    for name, conf in configs.items():
        require(name.strip() and isinstance(conf, dict), "Thiếu tên hoặc dữ liệu cấu hình")
        passed, cost = conf.get('passed'), conf.get('total_cost')
        require(isinstance(passed, dict) and set(passed) == set(tasks), f"{name} thiếu hoặc thừa bài")
        require(all(count(x) and x <= repeats for x in passed.values()), f"{name} có số lượt đạt không hợp lệ")
        require(isinstance(conf.get('completed'), dict) and set(conf['completed']) == set(tasks)
                and all(count(v) and v == repeats for v in conf['completed'].values()), f"{name} chưa đủ lượt theo từng bài")
        require(number(cost), f"{name} thiếu chi phí hoặc chi phí âm")
        wins = sum(passed.values())
        stable = sum(x == repeats for x in passed.values())
        total = len(tasks) * repeats
        info = dict(passed=wins, attempts=total, pass_rate=ratio(wins, total),
                    stable=stable, tasks=len(tasks), stable_rate=ratio(stable, len(tasks)),
                    cost_per_pass=shown(exact(cost)/wins) if wins else None, unit=data['unit'],
                    failed_mandatory=[k for k in mandatory if passed[k] < repeats],
                    within_cap=None if cap is None or wins == 0 else exact(cost) <= exact(cap) * wins,
                    precision=None, recall=None)
        if 'review' in conf:
            r = conf['review']
            require(isinstance(r, dict), f"{name} thiếu bộ đếm rà soát")
            judged, correct, known, found = [r.get(k) for k in ('judged', 'correct', 'known', 'found')]
            require(all(count(x) for x in (judged,correct,known,found))
                    and found <= correct <= judged and found <= known, f"{name} có bộ đếm rà soát không hợp lệ")
            info.update(precision=ratio(correct, judged), recall=ratio(found, known),review_counts=r)
        result[name] = info
    return result

if __name__ == '__main__':
    # Khi chuyển hướng trên Windows, dùng UTF-8 để giữ nguyên tiếng Việt trong JSON và trợ giúp.
    if sys.platform == "win32":
        for stream in (sys.stdout, sys.stderr):
            if not stream.isatty():
                stream.reconfigure(encoding="utf-8")

    if sys.argv[1:] in (["-h"], ["--help"]):
        print("Cách dùng: python tinh_chi_so.py du-lieu.json")
        print("Đọc tệp JSON cục bộ và in các chỉ số đánh giá theo từng cấu hình dưới dạng JSON.")
        print("Ví dụ từ thư mục Skill: python scripts/tinh_chi_so.py assets/vi-du.json")
        print("  -h, --help  Hiển thị trợ giúp và thoát.")
        sys.exit(0)

    try:
        require(len(sys.argv) == 2, "Cách dùng: python tinh_chi_so.py du-lieu.json")
        src = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'), object_pairs_hook=clean_obj, parse_float=Decimal)
        print(json.dumps(score(src), indent=2, ensure_ascii=False, allow_nan=False))
    except (ValueError, OSError, OverflowError, DecimalException) as error:
        print(str(error), file=sys.stderr)
        sys.exit(2)
