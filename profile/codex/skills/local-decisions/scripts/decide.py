"""CPU-only, offline finite-choice suggestions. Accept JSON or a JSON Lines stream."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from time import perf_counter

SKILL = Path(__file__).resolve().parents[1]
RUNTIME = SKILL.parents[1] / "runtimes/local-decisions"


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate keys")
    return obj


def requests(path, stream):
    if stream:
        seen = False
        while raw := sys.stdin.buffer.readline(131074):
            seen = True
            if len(raw) == 131074 and not raw.endswith(b"\n"):
                yield b""
                return
            yield raw.removesuffix(b"\n").removesuffix(b"\r")
        if not seen:
            yield b""
    elif path == "-":
        yield sys.stdin.buffer.read(131073)
    else:
        with open(path, "rb") as f:
            yield f.read(131073)


def probability(v):
    return type(v) in (int, float) and 0 <= v <= 1


def validate(data):
    def text(s, limit):
        return (isinstance(s, str) and 0 < len(s) <= limit and s.strip()
                and "<mask>" not in s and "\0" not in s and s.encode("utf8"))

    if not isinstance(data, dict) or set(data) - {"question", "labels", "texts", "threshold"}:
        raise ValueError("fields")
    labels, texts = data.get("labels"), data.get("texts")
    if not text(data.get("question"), 300):
        raise ValueError("question")
    if (not isinstance(labels, dict) or not 2 <= len(labels) <= 8
            or len({k.casefold() for k in labels}) != len(labels)
            or not all(re.fullmatch("[A-Za-z][A-Za-z0-9_-]{0,31}", k) and text(v, 200)
                       for k, v in labels.items())):
        raise ValueError("labels")
    if not isinstance(texts, list) or not 1 <= len(texts) <= 32 or not all(text(s, 8192) for s in texts):
        raise ValueError("texts")
    if "threshold" in data and not probability(data["threshold"]):
        raise ValueError("threshold")


def load_model(path):
    manifest = json.loads((SKILL / "assets/model.json").read_bytes())
    for name in manifest["sha256"]:
        if not (path / name).is_file():
            raise FileNotFoundError(name)
    os.environ.update(HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",
                      TOKENIZERS_PARALLELISM="false", OMP_NUM_THREADS="4", MKL_NUM_THREADS="4")
    import torch
    import laya
    torch.set_num_threads(4)
    return laya.load(str(path.resolve()), device="cpu", backend="eager",
                     expected_sha256=manifest["sha256"])


def gate(scores, threshold):
    if (len(scores) < 2 or not all(map(probability, scores.values()))
            or abs(sum(scores.values()) - 1) > 0.00051):
        raise ValueError("scores")
    label, second = sorted(scores, key=scores.get, reverse=True)[:2]
    score = scores[label]
    reason = None
    if threshold is None:
        reason = "no_threshold"
    elif label.lower() in {"other", "unknown", "review"}:
        reason = "fallback"
    elif score <= scores[second]:
        reason = "tie"
    elif score < threshold:
        reason = "below_threshold"
    return dict(label=label, score=score, scores=scores, reason=reason,
                decision="review" if reason else "suggest")


def predict(model, data):
    validate(data)
    labels = data["labels"]
    question = data["question"]
    # Match Laya 0.4's question budget before its silent clipping of option text.
    def tokens(s):
        return len(model.tok(s, add_special_tokens=False)["input_ids"])
    sizes = [tokens(f" {k}: {v}") for k, v in labels.items()]
    budget = model.cfg["head_max_len"] - sum(sizes) - len(sizes)
    if max(sizes) > 48 or budget < max(16, tokens("choice question: " + question)):
        raise ValueError("shorten question or label descriptions")
    q = {"route": dict(type="choice", criteria=labels, instructions=question)}
    start = perf_counter()
    response = model.predict_batch(data["texts"], q, batch_size=2)
    if len(response) != len(data["texts"]):
        raise RuntimeError("incomplete batch")
    rows = []
    for r in response:
        usage = r["usage"]
        answer = r["answers"]["route"]
        if usage["truncated"] or usage.get("options"):
            rows.append(dict(decision="review", label=None, score=None, scores=None,
                             reason="truncated" if usage["truncated"] else "collapsed_options"))
            continue
        scores = answer["probabilities"]
        if set(scores) != set(labels) or answer["choice"] not in labels:
            raise RuntimeError("unknown label")
        row = gate(scores, data.get("threshold"))
        if row["score"] != scores[answer["choice"]]:
            raise RuntimeError("inconsistent winner")
        rows.append(row)
    return dict(status="ok", device=str(model.device), model="laya-multilingual",
                results=rows, inference_ms=round(1000 * (perf_counter() - start), 2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", help="UTF-8 JSON file or - for stdin")
    parser.add_argument("--stream", action="store_true", help="read JSON Lines on stdin until EOF")
    args = parser.parse_args()
    if args.stream and args.request != "-":
        parser.error("--stream requires -")
    model = None
    code = 0
    try:
        for raw in requests(args.request, args.stream):
            try:
                if len(raw) > 131072:
                    raise ValueError("too large")
                data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
                validate(data)
            except (ValueError, RecursionError):
                print('{"status":"invalid_input"}', flush=True)
                code = 2
                continue
            elapsed = 0
            stage = "load"
            try:
                if model is None:
                    start = perf_counter()
                    model = load_model(RUNTIME / "model")
                    elapsed = perf_counter() - start
                stage = "predict"
                result = predict(model, data)
                result["load_ms"] = round(1000 * elapsed, 2)
                print(json.dumps(result, allow_nan=False), flush=True)
            except Exception as exc:
                print(json.dumps(dict(status="error", stage=stage, error=type(exc).__name__)), flush=True)
                return 2
    except (OSError, ValueError):
        print('{"status":"invalid_input"}')
        return 2
    return code


def launch():
    python = RUNTIME / "venv/Scripts/python.exe"
    if not python.is_file():
        print('{"status":"runtime_missing"}')
        return 2
    if Path(sys.executable).resolve() != python.resolve() or not sys.flags.isolated:
        return subprocess.run([str(python), "-I", "-B", "-X", "utf8", str(Path(__file__).resolve()),
                               *sys.argv[1:]], check=False).returncode
    return main()


if __name__ == "__main__":
    raise SystemExit(launch())
