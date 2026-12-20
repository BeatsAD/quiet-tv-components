"""Sign or verify the desktop media feed. Never upload the private key."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "app/src/main/assets/components/media-public.der"
KEY_ID = "quiettv-desktop-media-1"
FEED = ROOT / "feeds/desktop-media.json"
PROFILES = ("standard", "legacy14", "legacy19")


def validate(data):
    assert data["schema"] == 1 and data["revision"] >= 1
    assert set(data["profiles"]) == set(PROFILES)
    for profile, catalog in data["profiles"].items():
        assert set(catalog) == {"holiday", "rest", "previews"} | ({"ambience"} if profile == "standard" else set())
        for kind, spec in catalog.items():
            path = ROOT / "media" / spec["file"]
            assert re.fullmatch("QuietTV_" + kind + "_[a-f0-9]{16}.zip", spec["file"])
            blob = path.read_bytes()
            digest = hashlib.sha256(blob).hexdigest()
            assert digest == spec["sha256"] and path.name == f"QuietTV_{kind}_{digest[:16]}.zip"
            assert 0 < len(blob) == spec["bytes"] <= 16 * 1024 * 1024
            ext = {"holiday": "png" if profile == "legacy14" else "webp", "rest": "webp",
                   "previews": "jpg", "ambience": "ogg"}[kind]
            with zipfile.ZipFile(path) as z:
                names = z.namelist()
                assert z.testzip() is None
                assert len(set(names)) == len(names) == dict(holiday=57, rest=3, previews=6, ambience=2)[kind]
                for entry in z.infolist():
                    assert entry.compress_type == zipfile.ZIP_STORED
                    assert re.fullmatch(r"[a-zA-Z0-9_-]+\." + ext, entry.filename)
                    if kind == "ambience":
                        start, size = spec["audio"][entry.filename]
                        assert blob[start:start + size] == z.read(entry)
    print("Verified all profiles, ZIP contents and audio ranges")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--key", type=Path)
    parser.add_argument("--revision", type=int)
    parser.add_argument("--input", type=Path, help="Parent of the three profile directories")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without Python optimization")
    if args.key:
        if not args.input or not args.revision:
            parser.error("Signing requires input and revision")
        key = subprocess.check_output(["openssl", "pkey", "-in", args.key, "-pubout", "-outform", "DER"])
        if key != PUBLIC.read_bytes():
            parser.error("Unexpected signing key")
        if FEED.exists():
            previous = json.loads(base64.b64decode(json.loads(FEED.read_text())["payload"]))
            if args.revision <= previous["revision"]:
                parser.error("Increase revision")
        (ROOT / "media").mkdir(exist_ok=True)
        profiles = {}
        for profile in PROFILES:
            base = args.input / profile
            profiles[profile] = json.loads((base / "assets/media-packs.json").read_text())
            for kind, spec in profiles[profile].items():
                assert re.fullmatch("QuietTV_(holiday|rest|previews|ambience)_[a-f0-9]{16}.zip", spec["file"])
                dest = ROOT / "media" / spec["file"]
                content = (base / "archives" / dest.name).read_bytes()
                if not dest.exists():
                    with dest.open("xb") as file:
                        file.write(content)
                assert dest.read_bytes() == content
        data = dict(schema=1, revision=args.revision, profiles=profiles)
        validate(data)
        payload = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
        signed = subprocess.check_output(["openssl", "dgst", "-sha256", "-sign", args.key], input=payload)
        envelope = dict(keyId=KEY_ID, payload=base64.b64encode(payload).decode(), signature=base64.b64encode(signed).decode())
        FEED.write_text(json.dumps(envelope, separators=(",", ":")) + "\n")
    envelope = json.loads(FEED.read_text())
    assert envelope["keyId"] == KEY_ID
    payload = base64.b64decode(envelope["payload"], validate=True)
    signature = base64.b64decode(envelope["signature"], validate=True)
    import os
    read_fd, write_fd = os.pipe()
    try:
        os.write(write_fd, signature)
        os.close(write_fd)
        subprocess.run(["openssl", "dgst", "-sha256", "-keyform", "DER", "-verify", PUBLIC,
                        "-signature", f"/dev/fd/{read_fd}"], input=payload, pass_fds=(read_fd,), check=True)
    finally:
        os.close(read_fd)
    validate(json.loads(payload))


if __name__ == "__main__":
    main()
