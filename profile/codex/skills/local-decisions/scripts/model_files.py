"""Check pinned artifacts offline, or fetch only missing files with --fetch."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import urllib.request

SKILL = Path(__file__).resolve().parents[1]
MODEL = SKILL.parents[1] / "runtimes/local-decisions/model"
META = json.loads((SKILL / "assets/model.json").read_bytes())
TOKEN_CONFIG = "tokenizer/tokenizer_config.json"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def normalize(raw):
    if hashlib.sha256(raw).hexdigest() != META["source_tokenizer_config_sha256"]:
        raise ValueError("unexpected original tokenizer config")
    config = json.loads(raw)
    # Precompute the Laya 0.4 compatibility rewrite so subsequent loads are read-only.
    config["extra_special_tokens"] = {f"extra_{i}": v for i, v in enumerate(config["extra_special_tokens"])}
    return (json.dumps(config, indent=2).replace("\n", "\r\n")).encode("ascii")


def verify(root, fetch=False):
    for name, expected in META["sha256"].items():
        dest = root / name
        if not dest.exists() and fetch:
            dest.parent.mkdir(parents=True, exist_ok=True)
            url = f"https://huggingface.co/{META['repo']}/resolve/{META['revision']}/{name}"
            with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
                file = Path(temp) / "download"
                with urllib.request.urlopen(url, timeout=120) as response, file.open("xb") as out:
                    while chunk := response.read(1048576):
                        out.write(chunk)
                if name == TOKEN_CONFIG:
                    file.write_bytes(normalize(file.read_bytes()))
                if digest(file) != expected:
                    raise ValueError("download mismatch " + name)
                file.rename(dest)
        if digest(dest) != expected:
            raise ValueError("installed mismatch " + name)
        print("OK", name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    verify(MODEL, parser.parse_args().fetch)
