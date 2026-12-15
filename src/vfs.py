from dataclasses import dataclass
from pathlib import Path
import shutil


@dataclass
class Node:
    """Каталог хранит None, обычный файл хранит снимок байтов."""

    data: bytes | None = None
    owner: str = "user"


class VFS:
    """Снимок каталога. Только reset изменяет источник."""

    def __init__(self, path):
        if linked(path):
            raise ValueError("Источник VFS должен быть обычным каталогом")
        self.path = path.resolve(strict=True)
        self.reload()

    def reload(self):
        self.nodes = {"/": Node()}
        self.load_dir(self.path)

    def load_dir(self, folder):
        for entry in folder.iterdir():
            if linked(entry) or entry.is_mount():
                raise ValueError(f"Внешняя ссылка или точка монтирования: {entry}")
            key = "/" + entry.relative_to(self.path).as_posix()
            if entry.is_dir():
                self.nodes[key] = Node()
                self.load_dir(entry)
            elif entry.is_file():
                self.nodes[key] = Node(entry.read_bytes())
            else:
                raise ValueError(f"Неподдерживаемый тип файла: {entry}")

    def reset(self):
        if self.path in (Path(self.path.anchor), Path.home().resolve()):
            raise ValueError("Системный или домашний каталог")
        try:
            for entry in self.path.iterdir():
                if entry.is_symlink():
                    entry.unlink()
                elif entry.is_dir():
                    shutil.rmtree(entry)
                else:
                    entry.unlink()
        finally:
            self.reload()


def linked(path):
    return path.is_symlink() or getattr(path, "is_junction", lambda: False)()
