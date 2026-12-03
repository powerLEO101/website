#!/usr/bin/env python3
"""Run python3 generate.py in your content directory. Requires pandoc."""

import os
from pathlib import Path
import shutil
import subprocess


def find_sources(output, extensions):
    for root, dirs, files in os.walk("."):
        folder = Path(root)
        dirs[:] = [name for name in dirs
                   if not name.startswith(".") and folder / name != output]
        for name in files:
            source = folder / name
            if not name.startswith(".") and source.suffix.lower() in extensions and source.is_file():
                yield source


def main():
    if not shutil.which("pandoc"):
        raise SystemExit("Install pandoc first, then run python3 generate.py.")

    extensions = {".md", ".markdown", ".rst", ".org", ".txt", ".textile",
                  ".html", ".htm", ".docx", ".odt", ".tex"}
    output = Path("site")
    sources = sorted(find_sources(output, extensions))
    if not sources:
        raise SystemExit("No supported documents found in the current directory.")
    if len({p.with_suffix(".html") for p in sources}) != len(sources):
        raise SystemExit("Documents with the same stem would overwrite each other; rename them first.")

    assets = Path(__file__).resolve().parent
    for source in sources:
        destination = output / source.with_suffix(".html")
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


if __name__ == "__main__":
    main()
