#!/usr/bin/env python3
"""Dispatch a single operation to the current project's running DDEV web service."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("check", help="verify the project and web environment")
    commands.add_parser("list", help="list files below a project-relative directory").add_argument("path")
    read = commands.add_parser("read", help="read a UTF-8 file with line numbers")
    read.add_argument("path")
    read.add_argument("--start", type=int, default=1)
    read.add_argument("--lines", type=int, default=160)
    test = commands.add_parser("test", help="run a reviewed, offline test file inside DDEV")
    test.add_argument("runner", choices=("phpunit", "node", "vitest", "jest"))
    test.add_argument("path", help="project-relative test file")
    test.add_argument("--config", help="project-relative PHPUnit XML configuration")
    request = commands.add_parser("request", help="GET one reviewed path on the DDEV web service only")
    request.add_argument("path", help="local path starting with /, never a URL")
    request.add_argument("--contains", help="check for a non-sensitive literal in a small response")
    save = commands.add_parser("save", help="save Markdown from stdin and update the project's .gitignore")
    save.add_argument("key", help="extension key or safe package slug")
    save.add_argument("--output", help="custom project folder or .md file to ignore individually (default: ignore security-audits/)")
    args = parser.parse_args()
    endpoint = os.environ.get("DOCKER_HOST", "")
    if endpoint and not endpoint.startswith(("unix://", "npipe://")):
        parser.error("Remote or network Docker endpoints are not allowed. Use local DDEV.")
    root = Path.cwd()
    if not (root / ".ddev/config.yaml").is_file():
        parser.error("Run from the root of the intended local DDEV development project.")
    info = subprocess.run(["ddev", "--skip-hooks", "describe", "-j"],
                          check=True, stdout=subprocess.PIPE)
    project = json.loads(info.stdout)["raw"]
    if project["status"] != "running" or Path(project["approot"]).resolve() != root:
        parser.error("Expected this exact DDEV project to be running. No audit performed.")
    if args.action == "save" and args.output and Path(args.output).is_absolute():
        try:
            args.output = str(Path(args.output).relative_to(root))
        except ValueError:
            parser.error("Specify an output inside this DDEV project.")
    worker = Path(__file__).with_name("web.py").read_text(encoding="utf-8")
    # Send trusted skill code as one raw argument. Reserve stdin for Markdown.
    result = subprocess.run([
        "ddev", "--skip-hooks", "exec", "--service", "web", "--raw", "--",
        "/usr/bin/python3", "-IS", "-c", worker, project["name"], json.dumps(vars(args))
    ])
    return result.returncode


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, TypeError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(f"DDEV verification or dispatch failed ({type(error).__name__}). Check DDEV and its JSON output.")
