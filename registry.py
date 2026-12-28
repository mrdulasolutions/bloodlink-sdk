"""Offline adapter metadata catalog. Never imports or invokes adapter code."""

import argparse
import hashlib
import json
import os
import re
import stat
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUILTINS = {"mentra-live": ROOT / "catalog" / "mentra-live.json"}
FIELDS = {"schema", "id", "name", "version", "transport", "actions"}
ENTRY_LIMIT = 16_384
INDEX_LIMIT = 262_144
MAX_ADAPTERS = 512


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _matches(value, pattern):
    return type(value) is str and re.fullmatch(pattern, value)


def _id(value):
    _require(_matches(value, r"[a-z][a-z0-9-]{0,62}"), "Invalid adapter id")
    return value


def validate(manifest):
    _require(
        type(manifest) is dict and set(manifest) == FIELDS, "Invalid manifest fields"
    )
    _require(
        type(manifest["schema"]) is int and manifest["schema"] == 1,
        "Unsupported schema",
    )
    _id(manifest["id"])
    _require(
        _matches(manifest["name"], r"[A-Za-z0-9][A-Za-z0-9 .()+_-]{0,79}"),
        "Invalid name",
    )
    _require(
        _matches(
            manifest["version"], r"(?:0|[1-9][0-9]{0,6})(?:\.(?:0|[1-9][0-9]{0,6})){2}"
        ),
        "Expected major.minor.patch",
    )
    _require(
        manifest["transport"] in ("ble", "usb", "serial", "network"),
        "Unsupported transport",
    )
    actions = manifest["actions"]
    _require(type(actions) is list and 1 <= len(actions) <= 64, "Invalid actions")
    _require(
        all(_matches(a, r"[a-z][a-z0-9_.-]{0,62}") for a in actions), "Invalid action"
    )
    _require(len(set(actions)) == len(actions), "Duplicate actions")
    return manifest


def _unique(pairs):
    result = dict(pairs)
    _require(len(result) == len(pairs), "Duplicate JSON key")
    return result


def _parse(data):
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=_unique)
    except RecursionError as exc:
        raise ValueError("Excessive JSON nesting") from exc


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _read(path, pin=None, limit=ENTRY_LIMIT):
    # Reject symlinks and non-regular files, including pipes, without waiting for input.
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as f:
        _require(stat.S_ISREG(os.fstat(fd).st_mode), "Expected a regular file")
        data = f.read(limit + 1)
    _require(len(data) <= limit, "Catalog file too large")
    if pin is not None:
        _require(_sha(data) == pin, "SHA-256 mismatch")
    return data


def _write_new(path, data):
    # Publish the entire file atomically without replacing an existing file or link.
    with tempfile.NamedTemporaryFile(dir=path.parent) as temp:
        temp.write(data)
        temp.flush()
        os.fsync(temp.fileno())
        os.link(temp.name, path)
    return {"file": str(path), "sha256": _sha(data)}


def _local():
    return Path(os.environ.get("BLOODLINK_REGISTRY", ROOT / ".local" / "registry"))


def _record(raw, origin):
    return {**validate(_parse(raw)), "origin": origin, "sha256": _sha(raw)}


def _get_raw(adapter_id):
    _id(adapter_id)
    if adapter_id in BUILTINS:
        raw = _read(BUILTINS[adapter_id])
        origin = "builtin"
    else:
        file = _local() / (adapter_id + ".json")
        pin = _read(file.with_suffix(".sha256"), limit=64).decode("ascii")
        raw = _read(file, pin)
        origin = "community"
    record = _record(raw, origin)
    _require(record["id"] == adapter_id, "Adapter id mismatch")
    return raw, record


def get_adapter(adapter_id):
    return _get_raw(adapter_id)[1]


def list_adapters():
    ids = set(BUILTINS)
    for path in _local().glob("*.json"):
        ids.add(_id(path.stem))
        _require(len(ids) <= MAX_ADAPTERS, "Too many adapters")
    return [get_adapter(key) for key in sorted(ids)]


def install(path, sha256):
    _require(_matches(sha256, r"[a-f0-9]{64}"), "Expected SHA-256 pin")
    raw = _read(Path(path), sha256)
    record = _record(raw, "community")
    key = record["id"]
    _require(key not in BUILTINS, "Cannot replace a builtin")
    root = _local()
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    dest = root / (key + ".json")
    if dest.exists():
        _require(
            get_adapter(key)["sha256"] == sha256,
            "Already installed with a different pin",
        )
        return record
    _require(len(list_adapters()) < MAX_ADAPTERS, "Too many adapters")
    pin = dest.with_suffix(".sha256")
    try:
        _write_new(pin, sha256.encode("ascii"))
    except FileExistsError:
        _require(
            _read(pin, limit=64) == sha256.encode("ascii"), "Conflicting local pin"
        )
    _write_new(dest, raw)
    return record


def build_index(directory):
    entries = {}
    for path in directory.glob("*.json"):
        if path.name == "index.json":
            continue
        record = _record(_read(path), "community")
        _require(record["id"] == path.stem, "Name files <id>.json")
        entries[path.stem] = record["sha256"]
        _require(len(entries) <= MAX_ADAPTERS, "Too many adapters")
    _require(entries, "Empty catalog")
    return _write_new(
        directory / "index.json", json.dumps(entries, sort_keys=True).encode()
    )


def _index(directory, pin):
    _require(_matches(pin, r"[a-f0-9]{64}"), "Expected index SHA-256 pin")
    entries = _parse(_read(directory / "index.json", pin, INDEX_LIMIT))
    _require(
        type(entries) is dict and 1 <= len(entries) <= MAX_ADAPTERS, "Invalid index"
    )
    for key, digest in entries.items():
        _id(key)
        _require(_matches(digest, r"[a-f0-9]{64}"), "Invalid pin")
    return entries


def search(directory, pin, query=""):
    matches = []
    for key, digest in _index(directory, pin).items():
        entry = _record(_read(directory / (key + ".json"), digest), "community")
        _require(entry["id"] == key, "Index id mismatch")
        terms = [key, entry["name"], entry["transport"], *entry["actions"]]
        if query.casefold() in " ".join(terms).casefold():
            matches.append(entry)
    return matches


def import_entry(directory, adapter_id, pin):
    entries = _index(directory, pin)
    _require(_id(adapter_id) in entries, "Missing catalog entry")
    path = directory / (adapter_id + ".json")
    digest = entries[adapter_id]
    _require(
        _record(_read(path, digest), "community")["id"] == adapter_id,
        "Index id mismatch",
    )
    return install(path, digest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="cmd", required=True)
    for name in (
        "list",
        "show",
        "export",
        "inspect",
        "install",
        "index",
        "search",
        "import",
    ):
        cmd = subs.add_parser(name)
        if name in ("index", "search", "import"):
            cmd.add_argument("directory", type=Path)
        if name in ("show", "export", "import"):
            cmd.add_argument("id")
        if name in ("export", "inspect", "install"):
            cmd.add_argument("file", type=Path)
        if name in ("install", "search", "import"):
            cmd.add_argument("--sha256", required=True)
        if name == "search":
            cmd.add_argument("--query", default="")
    arg = parser.parse_args()
    try:
        match arg.cmd:
            case "list":
                result = list_adapters()
            case "show":
                result = get_adapter(arg.id)
            case "export":
                result = _write_new(arg.file, _get_raw(arg.id)[0])
            case "inspect":
                result = _record(_read(arg.file), "uninstalled")
            case "install":
                result = install(arg.file, arg.sha256)
            case "index":
                result = build_index(arg.directory)
            case "search":
                result = search(arg.directory, arg.sha256, arg.query)
            case "import":
                result = import_entry(arg.directory, arg.id, arg.sha256)
        print(json.dumps(result, indent=2))
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Registry error: {exc}\n")


if __name__ == "__main__":
    main()
