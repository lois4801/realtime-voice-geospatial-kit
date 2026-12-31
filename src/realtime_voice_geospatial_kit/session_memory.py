"""Multi-turn WebSocket voice/chat session memory window manager with slot carry-over and TTL expiry."""

from __future__ import annotations

import json
import time
from typing import Callable

from .schemas import MemoryWindowConfig, SessionState, TurnMessage


def estimate_tokens(text: str) -> int:
    words = len(text.split())
    return max(1, int(words * 1.35))


class SessionMemoryManager:
    def __init__(
        self,
        config: MemoryWindowConfig | None = None,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self.config = config or MemoryWindowConfig()
        self._clock = clock or time.time
        self._sessions: dict[str, SessionState] = {}

    def get_or_create(self, session_id: str, channel: str = "websocket_voice") -> SessionState:
        now = self._clock()
        existing = self._sessions.get(session_id)
        if existing is not None:
            if (now - existing.last_activity_epoch) > self.config.idle_ttl_seconds:
                existing = None
            else:
                return existing

        state = SessionState(session_id=session_id, channel=channel, last_activity_epoch=now)
        self._sessions[session_id] = state
        return state

    def append_turn(
        self,
        session_id: str,
        role: str,
        text: str,
        language: str = "en",
        entities: dict[str, str] | None = None,
        pinned: bool = False,
    ) -> SessionState:
        state = self.get_or_create(session_id)
        now = self._clock()
        next_idx = (state.turns[-1].turn_index + 1) if state.turns else 1

        turn = TurnMessage(
            turn_index=next_idx,
            role=role,
            text=text.strip(),
            language=language,
            token_estimate=estimate_tokens(text),
            timestamp_epoch=now,
            pinned=pinned,
        )
        state.turns.append(turn)
        state.preferred_language = language
        state.last_activity_epoch = now

        if entities:
            state.slots.update(entities)

        self._compact_window(state)
        return state

    def _compact_window(self, state: SessionState) -> None:
        # Preserve pinned turns while evicting oldest unpinned turns to respect max_turns and max_tokens
        while len(state.turns) > self.config.max_turns or sum(t.token_estimate for t in state.turns) > self.config.max_tokens:
            evict_idx = next((i for i, t in enumerate(state.turns) if not t.pinned), None)
            if evict_idx is None:
                break
            if len(state.turns) == 1:
                break
            state.turns.pop(evict_idx)

    def snapshot_json(self, session_id: str) -> str:
        state = self.get_or_create(session_id)
        payload = {
            "session_id": state.session_id,
            "channel": state.channel,
            "preferred_language": state.preferred_language,
            "slots": state.slots,
            "turns": [
                {
                    "turn_index": t.turn_index,
                    "role": t.role,
                    "text": t.text,
                    "language": t.language,
                    "pinned": t.pinned,
                }
                for t in state.turns
            ],
        }
        return json.dumps(payload, sort_keys=True)
