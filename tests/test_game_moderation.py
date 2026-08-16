from game_moderation import AssetKind, ModerationRequest, moderate


class ReviewModerator:
    def classify(self, request: ModerationRequest) -> tuple[str, str]:
        return "review", "Needs a human decision before the event continues"


def test_live_event_enters_priority_moderation_queue() -> None:
    request = ModerationRequest(
        player_id="player-42",
        asset_id="event-banner-9",
        kind=AssetKind.LIVE_EVENT,
        text="Player-authored tournament banner",
        live=True,
    )

    decision = moderate(request, ReviewModerator())

    assert decision.queue == "live-review"
    assert decision.action == "review"
