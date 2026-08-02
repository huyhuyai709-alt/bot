"""Простое хранилище чатов с включённой защитой (JSON-файл)."""

import asyncio
import json
import os
from pathlib import Path


class Storage:
    def __init__(self, path: str) -> None:
        self._path = Path(path)
        self._lock = asyncio.Lock()
        self._enabled: set[int] = set()

    async def init(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        if self._path.exists():
            try:
                data = json.loads(self._path.read_text("utf-8"))
                self._enabled = {int(x) for x in data.get("enabled", [])}
            except (ValueError, OSError):
                self._enabled = set()

    async def _flush(self) -> None:
        tmp = self._path.with_suffix(".tmp")
        tmp.write_text(
            json.dumps({"enabled": sorted(self._enabled)}, ensure_ascii=False),
            encoding="utf-8",
        )
        os.replace(tmp, self._path)

    def is_enabled(self, chat_id: int) -> bool:
        return chat_id in self._enabled

    async def enable(self, chat_id: int) -> None:
        async with self._lock:
            self._enabled.add(chat_id)
            await self._flush()

    async def disable(self, chat_id: int) -> None:
        async with self._lock:
            self._enabled.discard(chat_id)
            await self._flush()
