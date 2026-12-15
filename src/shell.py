class Shell:
    """Разбор строки и выполнение встроенной команды."""

    def __init__(self):
        self.cwd = "/"
        self.closed = False

    def execute(self, line):
        words = line.split()
        if not words:
            return ""
        command, *args = words
        if command in ("ls", "cd"):
            return " ".join(words)
        if command == "exit" and not args:
            self.closed = True
            return ""
        raise ValueError(f"Неизвестная команда или аргументы: {line}")
