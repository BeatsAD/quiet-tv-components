"""Assemble one Pages tree without publishing Git metadata, credentials or movie history."""
from pathlib import Path
import shutil
import sys
import re

root = Path(__file__).resolve().parents[1]
data, site = map(Path, sys.argv[1:])
site.mkdir(parents=True, exist_ok=False)


def publish(source, destination):
    if source.is_symlink():
        raise ValueError(source)
    target = site / destination
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.is_file():
        shutil.copyfile(source, target)
    else:
        for path in source.rglob("*"):
            if path.is_symlink():
                raise ValueError(path)
            if path.is_file() and not any(x.startswith(".") or x == "__pycache__" for x in path.relative_to(source).parts):
                dest = target / path.relative_to(source)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, dest)


publish(root / "online/index.html", "index.html")
for name in ["icons", "screensavers", "media", "feeds"]:
    publish(root / name, name)
publish(root / "quotes/docs", "quotes")
publish(root / "cinema/index.html", "cinema/index.html")
publish(root / "cinema/assets/tmdb.svg", "cinema/tmdb.svg")
for file in data.rglob("*"):
    if file.is_symlink():
        raise ValueError(file)
    if not file.is_file():
        continue
    name = file.relative_to(data).as_posix()
    if re.fullmatch(r"(latest|calendar/\d{4}-\d{2}-\d{2})(\.signed)?\.json|images/[0-9]+/[0-9a-f]{64}\.jpg|days/\d{4}-\d{2}-\d{2}-r[0-9]+\.json", name):
        publish(file, "cinema/" + name)
for name in ("icons/latest.signed.json", "screensavers/latest.signed.json",
             "cinema/latest.signed.json", "quotes/index.html", "feeds/desktop-media.json"):
    if not (site / name).is_file():
        raise ValueError(name)
print("Published site inputs:", sum(1 for f in site.rglob("*") if f.is_file()))
