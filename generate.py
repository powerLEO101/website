#!/usr/bin/env python3
"""Run python3 generate.py in your content directory. Requires pandoc."""

import os
from pathlib import Path
import shutil
import subprocess


def find_sources(output, static, extensions):
    for root, dirs, files in os.walk("."):
        folder = Path(root)
        dirs[:] = [name for name in dirs
                   if not name.startswith(".") and folder / name not in (output, static)]
        for name in files:
            source = folder / name
            if not name.startswith(".") and source.suffix.lower() in extensions and source.is_file():
                yield source


def needs_rebuild(source, destination, shared_mtime):
    return (not destination.is_file() or destination.stat().st_mtime_ns
            < max(source.stat().st_mtime_ns, shared_mtime))


def main():
    if not shutil.which("pandoc"):
        raise SystemExit("Install pandoc first, then run python3 generate.py.")

    extensions = {".md", ".markdown", ".rst", ".org", ".txt", ".textile",
                  ".html", ".htm", ".docx", ".odt", ".tex"}
    output = Path("site")
    static = Path("static")
    sources = sorted(find_sources(output, static, extensions))
    if not sources:
        raise SystemExit("No supported documents found in the current directory.")
    if len({p.with_suffix(".html") for p in sources}) != len(sources):
        raise SystemExit("Documents with the same stem would overwrite each other; rename them first.")

    script = Path(__file__).resolve()
    assets = script.parent
    shared_mtime = max(p.stat().st_mtime_ns for p in
                       (script, assets / "page.template", assets / "style.css"))
    # embedded assets aren't tracked; run a clean build after changing them.
    for source in sources:
        destination = output / source.with_suffix(".html")
        if not needs_rebuild(source, destination, shared_mtime):
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        command = ["pandoc", str(source), "--standalone", "--to=html5",
                   "--template", str(assets / "page.template"),
                   "--css", str(assets / "style.css"),
                   "--metadata", "pagetitle=" + source.stem,
                   "--resource-path", os.pathsep.join((str(source.parent), ".")),
                   "--embed-resources", "--output", str(destination)]
        if source.suffix.lower() in {".md", ".markdown", ".txt"}:
            command.extend(["--from", "markdown-implicit_figures"])
        subprocess.run(command, check=True)
        print(destination)

    if static.is_dir():
        shutil.copytree(static, output, dirs_exist_ok=True)


if __name__ == "__main__":
    main()
