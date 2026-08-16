"""Run the typed game moderation service."""

from fastapi import FastAPI

from game_moderation import InfraiModerator, ModerationDecision, ModerationRequest, moderate

service = FastAPI(title="Game content moderation router")


@service.post("/moderate", response_model=ModerationDecision)
def moderate_content(request: ModerationRequest) -> ModerationDecision:
    return moderate(request, InfraiModerator())


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(service, host="127.0.0.1", port=8000)
