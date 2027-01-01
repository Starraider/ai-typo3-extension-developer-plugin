#!/usr/bin/env python3
"""Internal DDEV worker. Use ddev-audit.py --help for the public interface."""
import datetime
import http.client
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit


def project_root(name):
    env = os.environ
    if (env.get("IS_DDEV_PROJECT") != "true" or not name
            or env.get("DDEV_SITENAME") != name or not env.get("DDEV_APPROOT")
            or "DDEV_DOCROOT" not in env):
        raise ValueError("Missing or mismatched DDEV web environment.")
    context = env.get("TYPO3_CONTEXT", "")
    if context and context.split("/")[0] != "Development":
        raise ValueError("Expected a TYPO3 development context.")
    root = Path(env["DDEV_APPROOT"]).resolve(strict=True)
    if not (root / ".ddev/config.yaml").is_file():
        raise ValueError("Missing DDEV project configuration in web service.")
    return root


def inside(root, value):
    path = Path(value)
    if path.is_absolute() or ".." in path.parts or re.search(r"[\x00-\x1f\\]", value):
        raise ValueError("Use a plain project-relative path without traversal.")
    current = root
    for part in path.parts:
        current /= part
        if current.is_symlink():
            raise ValueError("Use the real project path. Symlinks are excluded.")
    return current


def inventory(root, folder):
    if not folder.is_dir():
        raise ValueError("Directory not found.")
    skipped = {".git", ".ddev", "node_modules", "typo3temp"}
    for base, directories, files in os.walk(folder, onerror=raise_error):
        for name in sorted(directories + files):
            path = Path(base) / name
            linked = path.is_symlink()
            excluded = name in skipped or (path.parent == folder and name in {"vendor", "var"})
            if name in directories:
                if not linked and not excluded:
                    continue
                directories.remove(name)
            print(json.dumps({"path": str(path.relative_to(root)),
                              "excluded": linked or excluded or not path.is_file()}))


def raise_error(error):
    raise error


def read_lines(path, start, lines):
    if not path.is_file() or start < 1 or lines < 1:
        raise ValueError("Expected a regular file and positive line range.")
    with path.open(encoding="utf-8") as source:
        for index, line in enumerate(source, 1):
            if index >= start + lines:
                break
            if index >= start:
                print(f"{index}\t{line.rstrip()}")


def run_test(root, runner, path, config):
    """Run one pre-reviewed test. The test itself must be isolated from external services."""
    test = inside(root, path)
    if not test.is_file():
        raise ValueError("Expected an existing test file.")
    if runner == "phpunit":
        if not test.name.endswith("Test.php"):
            raise ValueError("Select one PHPUnit *Test.php file.")
        command = ["php", str(inside(root, "vendor/bin/phpunit")), "--do-not-cache-result"]
        if config:
            xml = inside(root, config)
            if not xml.is_file() or not xml.name.endswith((".xml", ".xml.dist")):
                raise ValueError("Choose a local PHPUnit XML configuration.")
            command.extend(["--configuration", str(xml)])
    else:
        if config or not re.search(r"\.(test|spec)\.[cm]?[jt]sx?$", test.name):
            raise ValueError("Select a JS or TS .test or .spec file without --config.")
        if runner == "node":
            command = ["node", "--test"]
        elif runner in {"vitest", "jest"}:
            binary = root / "node_modules/.bin" / runner
            if not binary.resolve(strict=True).is_relative_to(root):
                raise ValueError("Test runner must be installed inside the project.")
            command = [str(binary)] + (["run"] if runner == "vitest" else ["--runInBand", "--runTestsByPath"])
        else:
            raise ValueError("Unknown test runner.")
    result = subprocess.run(
        [*command, str(test)], cwd=root, stdin=subprocess.DEVNULL, timeout=120,
        env={**os.environ, "CI": "true", "COMPOSER_DISABLE_NETWORK": "1", "npm_config_offline": "true"},
    )
    return result.returncode


def primary_origin():
    primary = urlsplit(os.environ.get("DDEV_PRIMARY_URL", ""))
    if primary.scheme not in {"http", "https"} or not re.fullmatch(r"[a-zA-Z0-9.-]+(:[0-9]+)?", primary.netloc):
        return None
    return f"{primary.scheme}://{primary.netloc}"


def local_request(path, contains):
    if not re.fullmatch(r"/(?!/)[!-~]*", path) or "\\" in path or "#" in path:
        raise ValueError("Use a local path starting with a single slash.")
    origin = primary_origin()
    if origin is None:
        raise ValueError("Expected a DDEV primary URL for local virtual host selection.")
    # This client neither uses proxy environment variables nor follows Location.
    connection = http.client.HTTPConnection("127.0.0.1", 80, timeout=10)
    try:
        connection.request("GET", path, headers={"Host": urlsplit(origin).netloc, "Accept-Encoding": "identity"})
        response = connection.getresponse()
        result = {"status": response.status, "redirect": 300 <= response.status < 400,
                  "has_csp": bool(response.getheader("Content-Security-Policy")),
                  "has_cache_control": bool(response.getheader("Cache-Control"))}
        if contains:
            content = response.read(1048577)
            if len(content) > 1048576 or response.getheader("Content-Encoding", "identity") != "identity":
                result["contains"] = None
            else:
                result["contains"] = contains.encode("utf-8") in content
        print(json.dumps(result))
    finally:
        connection.close()


def ignore_report(root, relative, default):
    # Anchor to the project root and treat glob characters in custom names literally.
    literal = "".join("\\" + char if char in "*?[]" else char for char in relative.as_posix())
    rule = "/security-audits/" if default else "/" + literal
    ignore = inside(root, ".gitignore")
    if ignore.exists() and (not ignore.is_file() or ignore.stat().st_nlink != 1):
        raise ValueError("Expected a regular, unlinked project .gitignore.")
    existing = ignore.read_bytes() if ignore.exists() else b""
    encoded = rule.encode("utf-8")
    if encoded not in existing.splitlines():
        newline = b"\r\n" if b"\r\n" in existing else b"\n"
        with ignore.open("ab") as target:
            if existing and not existing.endswith(b"\n"):
                target.write(newline)
            target.write(encoded + newline)
    if encoded not in ignore.read_bytes().splitlines():
        raise ValueError("Could not verify the project .gitignore entry.")
    # Some DDEV mounts lack Git metadata. Always write the rule before the report.
    verified = (root / ".git").exists()
    if verified:
        check = subprocess.run(["git", "-c", "core.fsmonitor=false", "check-ignore", "--quiet",
                                "--", str(relative)], cwd=root)
        if check.returncode:
            raise ValueError("Git did not confirm the ignore rule. Check tracked files and nested rules.")
    return rule, verified


def save_report(root, key, output, data):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", key):
        raise ValueError("Use a simple extension key or package slug.")
    if not data.decode("utf-8").startswith("# ") or b"\n## " not in data:
        raise ValueError("Provide the complete Markdown report on stdin.")
    default = output is None
    path = inside(root, "security-audits" if default else output)
    if any(part.casefold() in {".git", ".gitignore"} for part in path.relative_to(root).parts):
        raise ValueError("Choose a destination outside Git metadata.")
    if path.suffix.lower() != ".md" or path.is_dir() or (output and output.endswith("/")):
        today = datetime.datetime.now(datetime.timezone.utc).date()
        stem = f"typo3-security-audit-{key}-{today}"
        folder = path
        path = folder / f"{stem}.md"
        number = 2
        while path.exists() or path.is_symlink():
            path = folder / f"{stem}-{number}.md"
            number += 1
    elif path.exists():
        raise FileExistsError(path)
    public = inside(root, os.environ["DDEV_DOCROOT"])
    # A Linux container may share a case-insensitive host filesystem.
    if Path(str(path).casefold()).is_relative_to(str(public).casefold()):
        raise ValueError("Report would be web-accessible. Choose a private destination.")
    os.umask(0o077)
    path.parent.mkdir(parents=True, exist_ok=True)
    relative = path.relative_to(root)
    rule, verified = ignore_report(root, relative, default)
    with path.open("xb") as report:
        report.write(data)
    if path.read_bytes() != data:
        raise ValueError("Report verification failed.")
    print(json.dumps({"verified": str(relative), "bytes": len(data),
                      "ignore_rule": rule, "git_verified": verified}))


def main(name, args):
    root = project_root(name)
    action = args["action"]
    if action == "check":
        print(json.dumps({"project": name, "root": str(root), "docroot": os.environ["DDEV_DOCROOT"],
                          "primary_origin": primary_origin()}))
    elif action == "list":
        inventory(root, inside(root, args["path"]))
    elif action == "read":
        read_lines(inside(root, args["path"]), args["start"], args["lines"])
    elif action == "test":
        return run_test(root, args["runner"], args["path"], args["config"])
    elif action == "request":
        local_request(args["path"], args["contains"])
    elif action == "save":
        save_report(root, args["key"], args["output"], sys.stdin.buffer.read())
    else:
        raise ValueError("Unknown operation.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        sys.exit(main(sys.argv[1], json.loads(sys.argv[2])))
    except subprocess.TimeoutExpired:
        sys.exit("DDEV test exceeded 120 seconds. Check for unfinished test processes.")
    except FileExistsError:
        sys.exit("Destination exists. Choose a new Markdown filename.")
    except (OSError, ValueError, KeyError, http.client.HTTPException) as error:
        sys.exit(str(error))
