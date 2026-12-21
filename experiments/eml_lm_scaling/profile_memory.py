"""Opt-in external facts. The caller selects a trusted, dedicated profile directory."""

import os
import re
import tempfile
from contextlib import suppress
from pathlib import Path


class MarkdownMemory:
    header = "# Remembered facts"

    def __init__(self, profile):
        self.path = Path(profile) / "memory.md"

    def read(self):
        if not self.path.exists():
            return {}
        lines = self.path.read_text(encoding="utf-8").splitlines()
        if not lines or lines[0] != self.header:
            raise ValueError("unexpected memory file, leaving it untouched")
        result = {}
        for line in lines[1:]:
            match = re.fullmatch(r"- `([a-z][a-z0-9_-]{0,63})` (.+)", line)
            if not match or match[1] in result:
                raise ValueError("invalid or duplicate memory entry")
            result[match[1]] = match[2]
        return result

    def _write(self, entries):
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        data = [self.header, *(f"- `{k}` {v}" for k, v in entries.items())]
        with tempfile.NamedTemporaryFile(dir=self.path.parent, delete=False) as tmp:
            name = tmp.name
        try:
            Path(name).write_text("\n".join(data) + "\n", encoding="utf-8")
            os.replace(name, self.path)
        finally:
            with suppress(FileNotFoundError):
                os.unlink(name)

    def remember(self, key, value):
        if not re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", key):
            raise ValueError("invalid fact name")
        if not value.strip() or not value.isprintable():
            raise ValueError("one printable line per entry")
        entries = self.read()
        entries[key] = value
        self._write(entries)

    def forget(self, key):
        entries = self.read()
        if key in entries:
            del entries[key]
            self._write(entries)

    def prompt(self, key, question, max_bytes=1024):
        value = self.read().get(key)
        if value is None:
            raise KeyError(key)
        text = (value + " " + question).encode()
        if len(text) > max_bytes:
            raise ValueError("prompt exceeds memory budget")
        return text
