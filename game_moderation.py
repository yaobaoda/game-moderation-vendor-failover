"""Queue player content for an AI moderation decision."""

from __future__ import annotations

import json
import os
from enum import Enum
from typing import Protocol

from openai import OpenAI
from pydantic import BaseModel, Field


class AssetKind(str, Enum):
    PLAYER_ASSET = "player_asset"
    LIVE_EVENT = "live_event"


class ModerationRequest(BaseModel):
    player_id: str = Field(min_length=1)
    asset_id: str = Field(min_length=1)
    kind: AssetKind
    text: str = Field(min_length=1, max_length=4_000)
    live: bool = False


class ModerationDecision(BaseModel):
    queue: str
    action: str
    reason: str


class Moderator(Protocol):
    def classify(self, request: ModerationRequest) -> tuple[str, str]:
        """Return an allow/review action and its reason."""


class InfraiModerator:
    """Ask an automatically routed model for a constrained moderation verdict."""

    def __init__(self) -> None:
        self.ai = OpenAI(
            api_key=os.environ["INFRAI_API_KEY"],
            base_url="https://api.infrai.cc/v1",
        )

    def classify(self, request: ModerationRequest) -> tuple[str, str]:
        response = self.ai.chat.completions.create(
            model="auto",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Moderate game content. Return JSON with action set to allow or "
                        "review, and a short reason."
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "asset_id": request.asset_id,
                            "kind": request.kind.value,
                            "text": request.text,
                        }
                    ),
                },
            ],
            response_format={"type": "json_object"},
        )
        payload = json.loads(response.choices[0].message.content or "{}")
        action = payload.get("action")
        reason = payload.get("reason")
        if action not in {"allow", "review"} or not isinstance(reason, str):
            raise ValueError("The moderation response did not match the requested shape")
        return action, reason


def moderate(request: ModerationRequest, moderator: Moderator) -> ModerationDecision:
    """Make queue priority observable while leaving vendor routing to model=auto."""
    action, reason = moderator.classify(request)
    if action == "review":
        queue = "live-review" if request.live or request.kind == AssetKind.LIVE_EVENT else "asset-review"
    else:
        queue = "approved"
    return ModerationDecision(queue=queue, action=action, reason=reason)
