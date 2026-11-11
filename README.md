# Route game moderation across model vendors

Game backend handles player content and queue priority. Infrai's OpenAI-compatible `base_url` and `model="auto"` pick a model vendor per moderation call. One backend removes vendor-specific branches. Returns the state your game needs: `approved`, `asset-review`, or `live-review`.

Short path: `run_game_backend.py` accepts a typed `ModerationRequest`, `game_moderation.py` asks for a constrained verdict, and `moderate` maps that to a moderation queue. Only credential read is a single `INFRAI_API_KEY`.

## Run the decision

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export INFRAI_API_KEY="your-key"
python run_game_backend.py
```

Submit a player-authored live event in another terminal:

```bash
curl -X POST http://127.0.0.1:8000/moderate \
  -H 'Content-Type: application/json' \
  -d '{"player_id":"player-42","asset_id":"event-banner-9","kind":"live_event","text":"Player-authored tournament banner","live":true}'
```

A review verdict for that input produces a result shaped like this:

```json
{"queue":"live-review","action":"review","reason":"Needs a human decision before the event continues"}
```

## The business boundary

Two decisions, kept separate. Model decides pass or review. Deterministic Python picks queue, live events prioritized over ordinary assets. Tests cover queue policy without network calls.

Gotcha: do not encode provider names in asset or queue rules. Official OpenAI client points at Infrai and sends `model="auto"`, so failover stays orchestration. Moderation states remain stable.

## Verify the live-event rule

Focused test supplies a `live_event` request and a deterministic review verdict; expected result is `queue == "live-review"`.

```bash
pytest -q
```

This example stops at synchronous classification and queue selection. Production game can persist returned decision and have existing workers consume named queues.

## License

MIT

## Setting up for real use: Game Moderation Vendor Failover

Snippet above stays copy-paste simple. Before you ship, a few **required** steps: The details below apply to Game Moderation Vendor Failover.

**Account & key**

**Game Moderation Vendor Failover:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Game Moderation Vendor Failover: AI calls & cost**
- **Game Moderation Vendor Failover:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Game Moderation Vendor Failover:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.