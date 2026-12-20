"""Verify the independently signed mobile update feed before site deployment."""
import base64
import json
from pathlib import Path
import subprocess
import tempfile

feeds = Path(__file__).resolve().parents[1] / "feeds"
envelope = json.loads((feeds / "mobile-v1.json").read_bytes())
assert envelope["keyId"] == "quiettv-mobile-update-1"
payload = base64.b64decode(envelope["payload"], validate=True)
with tempfile.NamedTemporaryFile() as sig:
    sig.write(base64.b64decode(envelope["signature"], validate=True))
    sig.flush()
    subprocess.run(["openssl", "dgst", "-sha256", "-keyform", "DER", "-verify",
                    feeds / "mobile-public.der", "-signature", sig.name], input=payload, check=True)

catalog = json.loads(payload)
assert catalog["schemaVersion"] == 1 and catalog["revision"] >= 2
releases = catalog["releases"]
assert isinstance(releases, list)
if catalog.get("noUpdate") is True:
    assert not releases
else:
    assert 1 <= len(releases) <= 50
    for release in releases:
        assert release["packageName"] == "home.quiet.mobile"
        tag = f"mobile-v{release['versionName']}-{release['versionCode']}"
        assert release["url"].startswith(f"https://github.com/BeatsAD/quiet-tv/releases/download/{tag}/")
        assert release["url"].endswith(".apk")
print("Verified mobile feed", catalog["revision"], "releases", len(releases))
