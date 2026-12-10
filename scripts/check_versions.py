"""Fail when a skill changes without a higher VERSION. Usage: check_versions.py <base-ref>"""

import re
import subprocess
import sys

VERSION = re.compile(r"(\d+)\.(\d+)\.(\d+)")


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], check=True, capture_output=True, text=True
    ).stdout


def version_at(ref: str, skill: str) -> tuple[int, ...] | None:
    path = f"{ref}:skills/{skill}/VERSION"
    shown = subprocess.run(
        ["git", "show", path], check=False, capture_output=True, text=True
    )
    match = VERSION.fullmatch(shown.stdout.strip())
    return tuple(int(part) for part in match.groups()) if match else None


def main(base_ref: str) -> int:
    base = git("merge-base", base_ref, "HEAD").strip()
    changed_paths = git(
        "diff", "--name-only", "--no-renames", base, "HEAD"
    ).splitlines()
    changed = {
        path.split("/")[1] for path in changed_paths if path.startswith("skills/")
    }
    errors = []
    for directory in git(
        "ls-tree", "-d", "--name-only", "HEAD", "skills/"
    ).splitlines():
        skill = directory.removeprefix("skills/")
        new = version_at("HEAD", skill)
        if new is None:
            errors.append(f"{directory}/VERSION is missing or not x.y.z")
        elif skill in changed:
            old = version_at(base, skill)
            if old is not None and new <= old:
                errors.append(f"{directory} changed: raise {directory}/VERSION")
    print("\n".join(errors) or "skill versions OK")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
