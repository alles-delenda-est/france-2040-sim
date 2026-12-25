"""Import ``economic-assumptions.json`` from ``budget_fr_sim_test`` at a pinned commit.

    python -m france_2040.sync_shared_assumptions <commit or branch>   # import, then review the diff
    python -m france_2040.sync_shared_assumptions main --check         # compare only: exit code 1 if
                                                                        # different, 2 if unreadable

The model never uses the network: it reads the copy stored in the repository.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from datetime import date

from france_2040.shared_assumptions import (
    DATA_FILE,
    SOURCE_FILE,
    validate,
    validate_used_values,
)

GIT_TIMEOUT_S = 60


def _git(cwd: str, *args: str) -> bytes:
    command = ["git", "-C", cwd, *args]
    return subprocess.run(command, check=True, capture_output=True, timeout=GIT_TIMEOUT_S).stdout


def fetch(repo: str, path: str, ref: str) -> tuple[bytes, str, str]:
    """File content, full commit and commit date of ``path`` at ``ref``."""
    for value, pattern in ((repo, r"[\w.-]+/[\w.-]+"), (path, r"[\w./-]+"), (ref, r"[\w./-]+")):
        if not re.fullmatch(pattern, value) or value.startswith(("-", "/")) or ".." in value:
            raise ValueError(f"invalid repository, path or reference: {value!r}")
    with tempfile.TemporaryDirectory() as tmp:
        _git(tmp, "init", "-q")
        _git(tmp, "fetch", "-q", "--depth", "1", "--", f"https://github.com/{repo}.git", ref)
        commit = _git(tmp, "rev-parse", "FETCH_HEAD^{commit}").decode().strip()
        day = _git(tmp, "show", "-s", "--format=%cs", commit).decode().strip()
        return _git(tmp, "show", f"{commit}:{path}"), commit, day


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("ref", nargs="?", help="commit or branch (default: the pinned commit)")
    parser.add_argument("--check", action="store_true", help="compare without writing")
    args = parser.parse_args(argv)
    source = json.loads(SOURCE_FILE.read_text("utf-8"))
    try:
        content, commit, day = fetch(source["repo"], source["path"], args.ref or source["commit"])
        data = json.loads(content.decode("utf-8"))  # as the model reads it: no other encoding
        validate(data)
        validate_used_values(data)
    except subprocess.CalledProcessError as error:
        print(f"git failed: {error.stderr.decode(errors='replace').strip()}", file=sys.stderr)
        return 2
    except (OSError, subprocess.TimeoutExpired) as error:  # git missing, or no answer
        print(f"git failed: {error}", file=sys.stderr)
        return 2
    except ValueError as error:
        print(f"refused: {error}", file=sys.stderr)
        return 2
    same = content == DATA_FILE.read_bytes()
    sha256 = hashlib.sha256(content).hexdigest()
    print(f"{source['repo']} {commit} ({day}), sha256 {sha256}: {'same' if same else 'different'}")
    if args.check:
        return 0 if same else 1
    DATA_FILE.write_bytes(content)
    if not same or commit != source["commit"]:
        source |= {
            "commit": commit,
            "commitDate": day,
            "fetchedAt": date.today().isoformat(),
            "sha256": sha256,
        }
        SOURCE_FILE.write_text(json.dumps(source, indent=2) + "\n", "utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
