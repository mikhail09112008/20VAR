import posixpath


class Shell:
    """Выполняет команды над снимком, хранит текущий каталог и статус."""

    def __init__(self, vfs=None):
        self.vfs = vfs
        self.cwd = "/"
        self.closed = False

    def execute(self, line):
        words = line.split()
        if not words:
            return ""
        handlers = {"ls": self.ls, "cd": self.cd, "tail": self.tail,
                    "pwd": self.pwd, "clear": self.clear, "exit": self.exit,
                    "chown": self.chown, "vfs-init": self.reset}
        command, *args = words
        if command not in handlers:
            raise ValueError(f"Неизвестная команда: {command}")
        return handlers[command](args)

    def resolve(self, arg):
        path = self.cwd if not arg.startswith("/") else "/"
        for part in arg.split("/"):
            if self.vfs.nodes[path].data is not None:
                raise ValueError(f"Не каталог: {path}")
            if part == "..":
                path = posixpath.dirname(path)
            elif part not in ("", "."):
                path = posixpath.join(path, part)
            if path not in self.vfs.nodes:
                raise ValueError(f"Путь не найден: {path}")
        return path

    def ls(self, args):
        detailed = args[:1] == ["-l"]
        if detailed:
            args = args[1:]
        usage(len(args) <= 1, "ls [-l] [путь]")
        path = self.resolve(args[0] if args else ".")
        if self.vfs.nodes[path].data is not None:
            keys = [path]
        else:
            keys = sorted(key for key in self.vfs.nodes if key != "/"
                          and posixpath.dirname(key) == path)
        return "\n".join(self.describe(key, detailed) for key in keys)

    def describe(self, path, detailed):
        name = posixpath.basename(path)
        node = self.vfs.nodes[path]
        if detailed:
            kind = "d" if node.data is None else "-"
            return f"{kind} {node.owner} {name}"
        return name

    def chown(self, args):
        usage(len(args) == 2, "chown владелец путь")
        owner, target = args
        path = self.resolve(target)
        self.vfs.nodes[path].owner = owner
        return ""

    def cd(self, args):
        usage(len(args) <= 1, "cd [каталог]")
        path = self.resolve(args[0] if args else "/")
        if self.vfs.nodes[path].data is not None:
            raise ValueError(f"Не каталог: {path}")
        self.cwd = path
        return ""

    def pwd(self, args):
        usage(not args, "pwd")
        return self.cwd

    def tail(self, args):
        count = 10
        if len(args) == 3 and args[0] == "-n":
            usage(args[1].isascii() and args[1].isdigit(), "tail -n N файл")
            count = int(args[1])
            args = args[2:]
        usage(len(args) == 1, "tail [-n N] файл")
        path = self.resolve(args[0])
        data = self.vfs.nodes[path].data
        if data is None:
            raise ValueError(f"Это каталог: {path}")
        lines = data.decode("utf-8-sig").splitlines()
        return "\n".join(lines[-count:]) if count else ""

    def reset(self, args):
        usage(not args, "vfs-init")
        self.vfs.reset()
        self.cwd = "/"
        return "VFS очищена"

    def clear(self, args):
        usage(not args, "clear")
        return ""

    def exit(self, args):
        usage(not args, "exit")
        self.closed = True
        return ""


def usage(valid, syntax):
    if not valid:
        raise ValueError(f"Формат: {syntax}")
