"""Create reproducible delivery archives from explicit file lists."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT/"dist"
CAMPAIGN = """Campaign.md index.html figures/Brief.pdf figures/margins.png
figures/margins.svg figures/timeline.png figures/timeline.svg""".split()
KIT = CAMPAIGN + """README.md replay.py docs/findings.md docs/provenance.md docs/release.md
feedback/README.md feedback/Feedback-Assistant.txt evidence/README.md evidence/expected.txt
evidence/SHA256SUMS reproducer/README.md reproducer/Source.swift reproducer/Detector.swift
reproducer/build.sh reproducer/check_trace.py tools/check.sh tools/check-page.sh
tools/print.sh tools/story.py tools/story.html tools/package.py tools/receiver.py tools/check-receiver.py docs/detection.md""".split()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest(base, name):
    files = {}
    for line in (ROOT/"evidence"/name).read_text().splitlines():
        expected, rel = line.split("  ")
        path = base/rel
        if not path.resolve().is_relative_to(base.resolve()) or digest(path) != expected:
            raise ValueError(rel)
        files[rel] = path
    return files


def pack(name, entries):
    target = DIST/(name+".zip")
    with ZipFile(target, "w") as out:
        if name == "ARD-Native-Traces":
            target.chmod(0o600)
        for key, path in sorted(entries.items()):
            if path.is_symlink() or ".." in Path(key).parts or Path(key).is_absolute():
                raise ValueError(key)
            entry = ZipInfo(key)
            entry.create_system = 3
            mode = 0o600 if path.suffix == ".ktrace" else 0o755 if path.stat().st_mode & 0o111 else 0o644
            entry.external_attr = (0o100000 | mode) << 16
            out.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED)
    with ZipFile(target) as check:
        if check.testzip() or set(check.namelist()) != set(entries):
            raise ValueError(target)
    return f"{digest(target)}  {target.name}\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", type=Path, help="add separate restricted native trace ZIP")
    args = parser.parse_args()
    DIST.mkdir(exist_ok=True)
    inputs = manifest(ROOT/"evidence", "SHA256SUMS")
    kit = {"ARD-Evidence/"+k: ROOT/k for k in KIT}
    kit.update({"ARD-Evidence/evidence/"+k: v for k,v in inputs.items()})
    result = pack("ARD-Evidence", kit)
    result += pack("ARD-Campaign", {"ARD-Campaign/"+k: ROOT/k for k in CAMPAIGN})
    if args.native:
        originals = manifest(args.native, "raw.sha256")
        entries = {"raw/"+k: v for k,v in originals.items()}
        entries["raw/SHA256SUMS"] = ROOT/"evidence/raw.sha256"
        result += pack("ARD-Native-Traces", entries)
    (DIST/"SHA256SUMS").write_text(result)
    print(result, end="")


if __name__ == "__main__":
    main()
