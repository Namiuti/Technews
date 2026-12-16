"""Apply and verify the exact approved documents for a video contribution."""

import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

SLUG = r"[a-z0-9][a-z0-9-]*"
ALLOWED_PATHS = {
    "namiuti/guias-ia-pratica": rf"guias/{SLUG}\.md|catalogo\.json|docs/index\.html|docs/guias/{SLUG}(?:/index)?\.html",
    "namiuti/technews": rf"digests/(?:README\.md|[0-9]{{4}}-[0-9]{{2}}/[0-9]{{4}}-[0-9]{{2}}-[0-9]{{2}}-{SLUG}\.md)",
    "namiuti/video-agent-harness": rf"case-studies/{SLUG}\.md",
}
SOURCE_KEY = r"video:(?:AVATAR|PROD-VIDEO)-[0-9]{3,}"


def read_package(inputs, repository):
    if not re.fullmatch(SOURCE_KEY, inputs["source_key"]):
        raise ValueError("Invalid video key")
    encoded = inputs["package"]
    if len(encoded) > 60000:
        raise ValueError("Package exceeds the workflow input limit")
    payload = base64.b64decode(encoded, validate=True)
    if hashlib.sha256(payload).hexdigest() != inputs["sha256"]:
        raise ValueError("Package hash mismatch")
    files = json.loads(payload)
    allowed = ALLOWED_PATHS[repository.lower()]
    if not isinstance(files, dict) or not 1 <= len(files) <= 8:
        raise ValueError("Expected one to eight approved files")
    for name, content in files.items():
        if not re.fullmatch(allowed, name) or not isinstance(content, str) or "\0" in content:
            raise ValueError("Package contains a disallowed file")
        path = Path(name)
        if any(part.is_symlink() for part in (path, *path.parents)):
            raise ValueError("Symbolic links are disallowed")
    return {Path(name): content.encode("utf-8") for name, content in files.items()}


def git(*args):
    return subprocess.check_output(["git", *args])


def main(mode):
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
    files = read_package(event["inputs"], os.environ["GITHUB_REPOSITORY"])
    state = Path(os.environ["RUNNER_TEMP"]) / "portfolio-base-sha"
    if mode == "apply":
        state.write_bytes(git("rev-parse", "HEAD"))
        for path, data in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        return
    if mode != "verify" or state.read_bytes() != git("rev-parse", "HEAD"):
        raise ValueError("Unexpected revision")
    changed = git("diff", "HEAD", "--name-only", "-z")
    untracked = git("ls-files", "--others", "--exclude-standard", "-z")
    paths = {Path(os.fsdecode(name)) for name in (changed + untracked).split(b"\0") if name}
    if paths - files.keys() or any(path.read_bytes() != data for path, data in files.items()):
        raise ValueError("Changes differ from the approved package")


if __name__ == "__main__":
    main(sys.argv[1])
