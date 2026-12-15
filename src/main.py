import tkinter as tk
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

    def run(self, line):
        self.write(f"{self.shell.cwd} $ {line}")
        try:
            result = self.shell.execute(line)
            if result:
                self.write(result)
        except (ValueError, OSError) as exc:
            self.write(f"Ошибка: {exc}")
        if self.shell.closed:
            self.root.destroy()


def main():
    root = tk.Tk()
    Terminal(root, "default", Shell())
    root.mainloop()


if __name__ == "__main__":
    main()
