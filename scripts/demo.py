"""Создать временный стенд и запустить терминал для каждого типа VFS."""

import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("script", type=Path)
    args = parser.parse_args()
    for name in ("minimal", "files", "deep"):
        with TemporaryDirectory() as temp:
            path = Path(temp) / name
            path.mkdir()
            if name != "minimal":
                (path / "log.txt").write_text(
                    "".join(f"{n}\n" for n in range(1, 13)), encoding="utf-8"
                )
                (path / "note.txt").write_text("Пример\n", encoding="utf-8")
            if name == "deep":
                leaf = path / "a/b/c"
                leaf.mkdir(parents=True)
                (leaf / "end.txt").write_text("Конец\n", encoding="utf-8")
            subprocess.run(
                [sys.executable, "-m", "src.main", "--vfs", str(path),
                 "--script", str(args.script)], check=True
            )


if __name__ == "__main__":
    main()
