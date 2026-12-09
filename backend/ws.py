"""Thread-safe WebSocket connection manager for /ws/alerts broadcasts."""

from __future__ import annotations

import asyncio
import logging
from typing import Any, Optional

from fastapi import WebSocket

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages active /ws/alerts WebSocket clients and thread-safe broadcasts."""

    def __init__(self) -> None:
        self._connections: set[WebSocket] = set()
        self._loop: Optional[asyncio.AbstractEventLoop] = None

    def set_event_loop(self, loop: asyncio.AbstractEventLoop) -> None:
        """Bind the FastAPI event loop so worker threads can schedule broadcasts."""
        self._loop = loop

    async def connect(self, websocket: WebSocket) -> None:
        """Accept and track a new WebSocket subscriber."""
        await websocket.accept()
        self._connections.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        """Remove a disconnected WebSocket subscriber cleanly."""
        self._connections.discard(websocket)

    @property
    def active_count(self) -> int:
        """Return number of currently connected clients."""
        return len(self._connections)

    async def broadcast(self, payload: dict[str, Any]) -> None:
        """Broadcast JSON payload to all active subscribers, pruning broken links."""
        if not self._connections:
            return
        dead: list[WebSocket] = []
        for ws in list(self._connections):
            try:
                await ws.send_json(payload)
            except Exception as exc:  # pragma: no cover - defensive disconnect cleanup
                logger.debug("Removing dead WebSocket subscriber: %s", exc)
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws)

    def broadcast_sync(self, payload: dict[str, Any]) -> None:
        """Schedule a broadcast safely from a synchronous background worker thread."""
        loop = self._loop
        if loop is None or loop.is_closed() or not self._connections:
            return
        try:
            running_loop = asyncio.get_running_loop()
        except RuntimeError:
            running_loop = None

        if running_loop is loop:
            loop.create_task(self.broadcast(payload))
            return

        future = asyncio.run_coroutine_threadsafe(self.broadcast(payload), loop)
        try:
            future.result(timeout=2.0)
        except Exception as exc:
            logger.debug("Timed out or failed broadcasting WS payload from worker: %s", exc)
