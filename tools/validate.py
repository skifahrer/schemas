#!/usr/bin/env python3
"""Validate mapson, servson, mapspack, mapszip, mapsaar, laysets, maps.json, traffic sign and regulation files against their schemas.

    pip install jsonschema
    tools/validate.py my-maps.mapson my-servers.servson Trip.mapspack Trip.mapszip maps.json
    tools/validate.py --expect-invalid tests/invalid/*
    tools/validate.py --signs ../traffic-signs/signs
    tools/validate.py --regulations ../traffic-signs/regulations

Each file is checked against the schema its name says: by extension, or `maps.json` /
`*.maps.json` for the catalog and `package.json` / `*.package.json` for a mapspack manifest;
`*.sign.json` for one country's traffic sign, `*.sign-names.json` for a sign's names and
`*.signs-data.json` for the traffic signs viewer's data.json, `*.regulations.json` for a
country's traffic regulations; `bulletin.json` / `*.avalanche-bulletin.json` for maptiles'
avalanche bulletin and `avalanche-bulletins.json` / `*.avalanche-bulletin-sources.json` for its sources;
`laysets.json` / `*.laysets.json` for a layer asset set's manifest.
A folder is read as a mapspack, or a layer asset set when named `*.laysets`; a .mapszip, .mapsaar or
.laysetsaar is unpacked into one first.
`--signs` reads a skifahrer/traffic-signs `signs/` folder, whose files are named after the
sign and country instead; `--regulations` its `regulations/` folder, one `<country>.json` each.
Exits 1 when any file does not come out as expected.
"""

import argparse
import hashlib
import json
import pathlib
import shutil
import struct
import subprocess
import sys
import tempfile

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCHEMAS = ROOT / "schema" / "v1"
NAMES = (
    "mapson",
    "servson",
    "mapszip",
    "mapspack",
    "maps",
    "sign",
    "sign-names",
    "signs-data",
    "regulations",
    "avalanche-bulletin",
    "avalanche-bulletin-sources",
    "laysets",
)
SUFFIXES = {
    ".mapson": "mapson",
    ".rikimap": "mapson",
    ".servson": "servson",
    ".mapszip": "mapszip-file",
    ".mapsaar": "mapsaar-file",
    ".laysetsaar": "laysetsaar-file",
}
MAGIC = b"RKZS"
CONTAINER_VERSIONS = (1, 2)

try:
    import liblzfse
except ImportError:
    liblzfse = None


def load(name):
    return json.loads((SCHEMAS / f"{name}.schema.json").read_text(encoding="utf-8"))


def validators(override=None):
    schemas = {name: load(name) for name in NAMES}
    # servson, mapspack and maps $ref mapson's $defs, signs-data and regulations sign's; under their real ids
    registry = Registry().with_resources((schema["$id"], Resource.from_contents(schema)) for schema in schemas.values())
    if override:
        schema = json.loads(pathlib.Path(override).read_text(encoding="utf-8"))
        schemas = {name: schema for name in schemas}
    made = {}
    for name, schema in schemas.items():
        Draft202012Validator.check_schema(schema)
        made[name] = Draft202012Validator(schema, registry=registry)
    return made


def kind_of(path):
    name = path.name.lower()
    if path.is_dir():
        return "laysets-dir" if name.endswith(".laysets") else "mapspack-dir"
    if name in ("maps.json", "maps-test.json") or name.endswith(".maps.json"):
        return "maps"
    if name == "package.json" or name.endswith(".package.json"):
        return "mapspack"
    if name == "bulletin.json":
        return "avalanche-bulletin"
    if name == "avalanche-bulletins.json":
        return "avalanche-bulletin-sources"
    if name == "laysets.json" or name.endswith(".laysets.json"):
        return "laysets"
    for kind in ("sign-names", "signs-data", "sign", "regulations", "avalanche-bulletin-sources", "avalanche-bulletin"):
        if name.endswith(f".{kind}.json"):
            return kind
    return SUFFIXES.get(path.suffix.lower(), "mapson")


def schema_issues(validator, document, where=""):
    found = sorted(validator.iter_errors(document), key=lambda e: list(e.absolute_path))
    return [f"{where}{e.json_path}: {e.message}" for e in found]


def json_issues(validator, data, where=""):
    try:
        document = json.loads(data)
    except ValueError as error:
        return [f"{where}not readable JSON: {error}"]
    return schema_issues(validator, document, where)


def catalog_issues(validator, data):
    """The schema, then what it can't say: no region id twice."""
    found = json_issues(validator, data)
    if found:
        return found
    seen = {}
    pending = [(f"$.{k}", v) for k, v in json.loads(data).items() if not k.startswith(("_", "$"))]
    while pending:
        where, area = pending.pop()
        if area.get("id") in seen:
            found.append(f"{where}: id {area['id']} is also {seen[area['id']]}")
        elif "id" in area:
            seen[area["id"]] = where
        for nest in ("regions", "subregions", "mountains", "ranges"):
            pending += [(f"{where}.{nest}.{k}", v) for k, v in (area.get(nest) or {}).items()]
    return sorted(found)


def mapszip_issues(checking, data):
    """The container: magic, version, manifest and each entry; then the mapspack it holds."""
    if len(data) < 9 or data[:4] != MAGIC:
        return ["not a mapszip: no RKZS magic"]
    if data[4] not in CONTAINER_VERSIONS:
        return [f"container version {data[4]} is not one of {CONTAINER_VERSIONS}"]
    (length,) = struct.unpack(">I", data[5:9])
    if 9 + length > len(data):
        return ["manifest runs past the end of the file"]
    try:
        manifest = json.loads(data[9 : 9 + length])
    except ValueError as error:
        return [f"manifest is not JSON: {error}"]
    found = schema_issues(checking["mapszip"], manifest, "manifest ")
    if found:
        return found
    offset = 9 + length
    bodies = {}
    for entry in manifest["entries"]:
        raw = data[offset : offset + entry["compressedSize"]]
        offset += entry["compressedSize"]
        if len(raw) < entry["compressedSize"]:
            return found + [f"{entry['path']}: payload ends early"]
        body = unpacked(entry, raw)
        if body is None:
            continue
        if len(body) != entry["size"] or hashlib.sha256(body).hexdigest() != entry["sha256"]:
            found.append(f"{entry['path']}: size or sha256 differs from the manifest")
        else:
            bodies[entry["path"]] = body
    if offset != len(data):
        found.append(f"{len(data) - offset} bytes after the last entry")
    if found or len(bodies) < len(manifest["entries"]):
        return found
    with tempfile.TemporaryDirectory() as folder:
        for path, body in bodies.items():
            target = pathlib.Path(folder, path)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(body)
        return mapspack_issues(checking, pathlib.Path(folder))


def unpacked(entry, raw):
    if entry.get("stored"):
        return raw
    if liblzfse is None:
        print(f"     note: {entry['path']} is LZFSE-packed; pip install pyliblzfse to check the mapspack")
        return None
    return liblzfse.decompress(raw)


def mapspack_issues(checking, folder):
    """A mapspack: map.mapson, package.json, and every file the manifest names."""
    found = []
    for name in ("map.mapson", "package.json"):
        if not (folder / name).is_file():
            found.append(f"no {name}")
    if found:
        return found
    mapson_data = (folder / "map.mapson").read_bytes()
    found += json_issues(checking["mapson"], mapson_data, "map.mapson ")
    manifest_data = (folder / "package.json").read_bytes()
    found += json_issues(checking["mapspack"], manifest_data, "package.json ")
    if found:
        return found
    mapson = json.loads(mapson_data)
    maps = mapson["maps"] if "maps" in mapson else [mapson]
    layer_ids = {str(layer.get("id", "")).upper() for one in maps for layer in one.get("stack", [])}
    for item in json.loads(manifest_data)["items"]:
        if item["layerID"].upper() not in layer_ids:
            found.append(f"package.json: layer {item['layerID']} is in no map of map.mapson")
        for path in ([item["tiles"]] if "tiles" in item else []) + item["files"]:
            if not (folder / path).is_file():
                found.append(f"package.json names {path}, which is not in the mapspack")
    for region in json.loads(manifest_data).get("regions", []):
        if not (folder / region["folder"]).is_dir():
            found.append(f"package.json names {region['folder']}, which is not in the mapspack")
    return found


def laysets_json_issues(validator, data, where=""):
    """The schema, then what it can't say: no asset name twice."""
    found = json_issues(validator, data, where)
    if found:
        return found
    seen = set()
    for asset in json.loads(data)["assets"]:
        if asset["name"] in seen:
            found.append(f"{where}asset {asset['name']} is named twice")
        seen.add(asset["name"])
    return found


def laysets_issues(checking, folder):
    """A layer asset set: laysets.json, and every file it names there with its size and sha256."""
    manifest = folder / "laysets.json"
    if not manifest.is_file():
        return ["no laysets.json"]
    data = manifest.read_bytes()
    found = laysets_json_issues(checking["laysets"], data, "laysets.json ")
    if found:
        return found
    for asset in json.loads(data)["assets"]:
        for entry in asset["files"]:
            path = folder / entry["file"]
            if not path.is_file():
                found.append(f"laysets.json names {entry['file']}, which is not in the set")
                continue
            body = path.read_bytes()
            if len(body) != entry["bytes"] or hashlib.sha256(body).hexdigest() != entry["sha256"]:
                found.append(f"{entry['file']}: size or sha256 differs from laysets.json")
    return found


def apple_archive_issues(checking, path, read):
    """Unpacked with Apple's `aa`, which only macOS has, then read as the folder it holds."""
    tool = shutil.which("aa")
    if not tool:
        return [f"a {path.suffix} is an Apple Archive: unpack it with `aa extract` and pass the folder"]
    with tempfile.TemporaryDirectory() as folder:
        done = subprocess.run([tool, "extract", "-i", str(path), "-d", folder], capture_output=True, text=True)
        if done.returncode:
            return [f"not an Apple Archive: {done.stderr.strip()}"]
        return read(checking, pathlib.Path(folder))


def signs_issues(checking, folder):
    """A traffic-signs `signs/` folder: every names file and country file, and that each
    says the category, sign and country its path says and names an image that is there."""
    found = []
    files = 0
    for names in sorted(folder.glob("*/*/*.json")):
        files += 1
        where = f"{names.relative_to(folder)} "
        if names.stem != names.parent.name:
            found.append(f"{where}is not named after its sign folder")
        found += json_issues(checking["sign-names"], names.read_bytes(), where)
    for meta in sorted(folder.glob("*/*/*/*.json")):
        files += 1
        category, sign, country = meta.relative_to(folder).parts[:3]
        where = f"{meta.relative_to(folder)} "
        if meta.name != f"{sign}-{country}.json":
            found.append(f"{where}is not named {sign}-{country}.json")
        data = meta.read_bytes()
        problems = json_issues(checking["sign"], data, where)
        found += problems
        if problems:
            continue
        document = json.loads(data)
        for key, value in (("category", category), ("sign", sign), ("country", country)):
            if document[key] != value:
                found.append(f"{where}{key} is {document[key]!r}, its path says {value!r}")
        for image in [document.get("image"), *document.get("archived", [])]:
            if image and image.get("file") and not (meta.parent / image["file"]).is_file():
                found.append(f"{where}names {image['file']}, which is not in its folder")
    if not files:
        found.append("no signs: pass the signs/ folder of a traffic-signs checkout")
    return found


def regulations_issues(checking, folder):
    """A traffic-signs `regulations/` folder: each `<country>.json` valid and of that country."""
    found = []
    files = sorted(folder.glob("*.json"))
    for path in files:
        where = f"{path.name} "
        data = path.read_bytes()
        problems = json_issues(checking["regulations"], data, where)
        found += problems
        if not problems and json.loads(data)["country"] != path.stem:
            found.append(f"{where}country is {json.loads(data)['country']!r}, its name says {path.stem!r}")
    if not files:
        found.append("no regulations: pass the regulations/ folder of a traffic-signs checkout")
    return found


def issues(checking, path):
    kind = kind_of(path)
    if kind == "mapspack-dir":
        return mapspack_issues(checking, path)
    if kind == "laysets-dir":
        return laysets_issues(checking, path)
    if kind == "mapsaar-file":
        return apple_archive_issues(checking, path, mapspack_issues)
    if kind == "laysetsaar-file":
        return apple_archive_issues(checking, path, laysets_issues)
    try:
        data = path.read_bytes()
    except OSError as error:
        return [f"not readable: {error}"]
    if kind == "mapszip-file":
        return mapszip_issues(checking, data)
    if kind == "maps":
        return catalog_issues(checking[kind], data)
    if kind == "laysets":
        return laysets_json_issues(checking[kind], data)
    return json_issues(checking[kind], data)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+")
    parser.add_argument("--expect-invalid", action="store_true", help="every file must FAIL validation")
    parser.add_argument("--schema", help="check every JSON file against this schema instead")
    parser.add_argument(
        "--signs", action="store_true", help="each argument is the signs/ folder of a traffic-signs checkout"
    )
    parser.add_argument(
        "--regulations",
        action="store_true",
        help="each argument is the regulations/ folder of a traffic-signs checkout",
    )
    args = parser.parse_args()

    checking = validators(args.schema)
    if args.signs or args.regulations:
        failed = False
        for name in args.files:
            folder = pathlib.Path(name)
            found = (signs_issues if args.signs else regulations_issues)(checking, folder)
            print(f"{'FAIL' if found else 'ok  '} {name}")
            for line in found[:200]:
                print(f"     {line}")
            if len(found) > 200:
                print(f"     … and {len(found) - 200} more")
            failed |= bool(found)
        return 1 if failed else 0

    failed = False
    for name in args.files:
        found = issues(checking, pathlib.Path(name))
        if args.expect_invalid:
            ok = bool(found)
            print(f"{'ok  ' if ok else 'FAIL'} {name}: {found[0] if found else 'validated, but should not have'}")
        else:
            ok = not found
            print(f"{'ok  ' if ok else 'FAIL'} {name}")
            for line in found:
                print(f"     {line}")
        failed |= not ok
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
