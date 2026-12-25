#!/usr/bin/env python3
"""Pin the latest stable Find Yoshi IT release after checking its asset hash."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

REPO = "goldberg-consulting/measured.one.trove"
CASK = Path(__file__).resolve().parents[1] / "Casks/find-yoshi-it.rb"


def version_tuple(version):
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Expected a stable three-part version")
    return tuple(map(int, version.split(".")))


def asset_sha256_digest(asset):
    digest = asset.get("digest")
    if isinstance(digest, str):
        match = re.fullmatch(r"sha256:([a-fA-F0-9]{64})", digest)
        if match:
            return match.group(1).lower()
    return None


def release_asset(release):
    if release.get("draft") or release.get("prerelease"):
        raise ValueError("Only published stable releases can update the cask")
    tag = release["tag_name"]
    if not tag.startswith("v"):
        raise ValueError("Expected a v-prefixed release tag")
    version = tag[1:]
    version_tuple(version)
    name = f"Find-Yoshi-IT-v{version}-macOS-arm64.zip"
    assets = {asset["name"]: asset for asset in release["assets"]}
    if name not in assets or assets[name]["state"] != "uploaded":
        raise ValueError(f"Release asset is not ready: {name}")
    if not 0 < assets[name]["size"] <= 512 * 1024 * 1024:
        raise ValueError("Unexpected release archive size")
    if "SHA256SUMS.txt" in assets:
        if assets["SHA256SUMS.txt"]["state"] != "uploaded":
            raise ValueError("Release asset is not ready: SHA256SUMS.txt")
        return version, name, None
    digest = asset_sha256_digest(assets[name])
    if digest is None:
        raise ValueError("Release asset is missing SHA256SUMS.txt and sha256 digest")
    return version, name, digest


def verify_digest(archive, expected):
    if not re.fullmatch(r"[a-fA-F0-9]{64}", expected):
        raise ValueError("Expected a 64-character hex sha256 digest")
    with archive.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != expected.lower():
        raise ValueError("Release archive checksum mismatch")
    return digest


def verify_checksum(archive, checksums):
    matches = re.findall(r"^([a-fA-F0-9]{64})\s+\*?" + re.escape(archive.name) + r"$", checksums, re.MULTILINE)
    if len(matches) != 1:
        raise ValueError("Expected exactly one checksum for the release archive")
    return verify_digest(archive, matches[0])


def main():
    release = json.loads(subprocess.check_output(["gh", "api", f"repos/{REPO}/releases/latest"]))
    version, asset, expected_digest = release_asset(release)
    content = CASK.read_text()
    current_match = re.search(r'^  version "([^"]+)"$', content, re.MULTILINE)
    if current_match is None:
        raise ValueError("Unexpected cask format")
    current = current_match.group(1)
    if version_tuple(version) < version_tuple(current):
        raise ValueError("Refusing to downgrade the cask")
    if version == current:
        print(f"Cask is already at {version}; existing checksum remains pinned.")
        return
    with tempfile.TemporaryDirectory() as folder:
        patterns = ["--pattern", asset]
        if expected_digest is None:
            patterns.extend(["--pattern", "SHA256SUMS.txt"])
        subprocess.run(["gh", "release", "download", "v" + version, "--repo", REPO,
                        *patterns, "--dir", folder], check=True)
        archive = Path(folder) / asset
        if expected_digest is None:
            digest = verify_checksum(archive, (Path(folder) / "SHA256SUMS.txt").read_text())
        else:
            digest = verify_digest(archive, expected_digest)
    content, versions = re.subn(r'^  version "[^"]+"$', f'  version "{version}"', content, count=1, flags=re.MULTILINE)
    content, hashes = re.subn(r'^  sha256 "[^"]+"$', f'  sha256 "{digest}"', content, count=1, flags=re.MULTILINE)
    if versions != 1 or hashes != 1:
        raise ValueError("Unexpected cask format")
    CASK.write_text(content)
    print(f"Updated find-yoshi-it to {version}")


if __name__ == "__main__":
    main()
