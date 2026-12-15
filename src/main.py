import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import tkinter as tk
from tkinter import messagebox
from src.vfs import VFS
from tkinter.scrolledtext import ScrolledText

from src.shell import Shell


class Terminal:
    """Окно терминала с историей команд и строкой ввода."""

    def __init__(self, root, name, shell):
        self.root = root
        self.shell = shell
        root.title(f"Эмулятор UNIX — {name}")
        self.log = ScrolledText(root, width=80, height=22, state="disabled")
        self.log.pack(fill="both", expand=True)
        self.entry = tk.Entry(root)
        self.entry.pack(fill="x")
        self.entry.bind("<Return>", self.submit)
        self.entry.focus_set()

    def write(self, text):
        self.log.configure(state="normal")
        self.log.insert("end", text + "\n")
        self.log.configure(state="disabled")
        self.log.see("end")

    def submit(self, event):
        line = self.entry.get()
        self.entry.delete(0, "end")
        self.run(line)

    def replay(self, lines):
        line = next(lines, None)
        if line is None:
            self.entry.configure(state="normal")
            self.entry.focus_set()
            return
        self.entry.configure(state="disabled")
        self.run(line)
        if not self.shell.closed:
            self.root.after(500, self.replay, lines)

    def run(self, line):
        self.write(f"{self.shell.cwd} $ {line}")
        try:
            if line.split() == ["vfs-init"]:
                path = self.shell.vfs.path
                if not messagebox.askyesno(
                    "Очистка VFS", f"Удалить всё содержимое каталога?\n{path}"
                ):
                    self.write("Очистка отменена")
                    return
            result = self.shell.execute(line)
            if line.split() == ["clear"]:
                self.log.configure(state="normal")
                self.log.delete("1.0", "end")
                self.log.configure(state="disabled")
            if result:
                self.write(result)
        except (ValueError, OSError) as exc:
            self.write(f"Ошибка: {exc}")
        if self.shell.closed:
            self.root.destroy()


def main():
    parser = argparse.ArgumentParser(description="Графический эмулятор UNIX")
    parser.add_argument("--vfs", type=Path, help="Каталог виртуальной ФС")
    parser.add_argument("--script", type=Path, help="Стартовый файл UTF-8")
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        path = args.vfs or Path(temp) / "default"
        if args.vfs is None:
            path.mkdir()
        if not path.is_dir():
            parser.error(f"Каталог VFS не найден: {path}")
        try:
            lines = (args.script.read_text(encoding="utf-8-sig").splitlines()
                     if args.script else [])
        except (OSError, UnicodeError) as exc:
            parser.error(str(exc))
        try:
            vfs = VFS(path)
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
        root = tk.Tk()
        terminal = Terminal(root, vfs.path.name, Shell(vfs))
        terminal.write(f"vfs = {path}\nscript = {args.script or '—'}")
        root.after(100, terminal.replay, iter(lines))
        root.mainloop()


if __name__ == "__main__":
    main()
