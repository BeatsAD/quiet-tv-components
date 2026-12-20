"""Check the signed catalog and all three representations of each screensaver."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1] / "screensavers"
raw = (root / "latest.signed.json").read_bytes()
signed = json.loads(raw)
payload = base64.b64decode(signed["payload"], validate=True)
with tempfile.NamedTemporaryFile() as sig:
    sig.write(base64.b64decode(signed["signature"], validate=True))
    sig.flush()
    subprocess.run(["openssl", "dgst", "-sha256", "-keyform", "DER", "-verify",
                    root / "public-key.der", "-signature", sig.name], input=payload, check=True)
catalog = json.loads(payload)
assert catalog["kind"] == "quiet-tv-screensavers" and catalog["version"] == 1
assert (root / "catalogs" / f"r{catalog['revision']}.json").read_bytes() == raw
for item in catalog["items"]:
    name = item["id"]
    hd = catalog["hd"][name]
    prefix = f"{name}-v{item['version']}"
    for path, size, digest in (
        (f"packs/{prefix}.zip", item["bytes"], item["sha256"]),
        (f"previews/{prefix}.jpg", item["previewBytes"], item["previewHash"]),
        (f"hd/{name}-v{hd['version']}-{hd['sha256']}.webp", hd["bytes"], hd["sha256"]),
    ):
        blob = (root / path).read_bytes()
        assert len(blob) == size and hashlib.sha256(blob).hexdigest() == digest, path
print(f"Validated {len(catalog['items'])} signed screensavers, previews and HD images")
