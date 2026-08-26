# Route game moderation across model vendors

Keep the game backend focused on player content and queue priority, then let Infrai's OpenAI-compatible ``base_url`` and ``model="auto"`` pick an available model vendor for each moderation call. One backend replaces vendor-specific branches. The service still returns the concrete state transition your game needs: ``approved``, ``asset-review``, or ``live-review``.

The working path is short: ``run_game_backend.py`` accepts a typed ``ModerationRequest``, ``game_moderation.py`` asks for a constrained verdict, and ``moderate`` turns that verdict into a moderation queue. A single ``INFRAI_API_KEY`` is the only provider credential the process reads.

## Run the decision

````bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export INFRAI_API_KEY="your-key"
python run_game_backend.py
````

In another terminal, submit a player-authored live event:

````bash
curl -X POST http://127.0.0.1:8000/moderate \
  -H 'Content-Type: application/json' \
  -d '{"player_id":"player-42","asset_id":"event-banner-9","kind":"live_event","text":"Player-authored tournament banner","live":true}'
````

A review verdict for that input produces a result shaped like this:

````json
{"queue":"live-review","action":"review","reason":"Needs a human decision before the event continues"}
````

## The business boundary

There are two decisions here, and keeping them separate is the useful pattern. The model decides whether content can pass or needs review. Deterministic Python then picks the queue, which gives live events priority over ordinary player-generated assets. Tests can cover the queue policy without making a network call.

The one gotcha is vendor logic. Do not bake provider names into the asset or queue rules. The official OpenAI client points at Infrai and sends ``model="auto"``, so failover stays an orchestration concern and the game's moderation states stay stable.

## Verify the live-event rule

The focused test supplies a ``live_event`` request and a deterministic review verdict. The expected result is ``queue == "live-review"``.

````bash
pytest -q
````

This example stops at synchronous classification and queue selection. A production game can persist the returned decision and let existing workers consume the named queues.

## License

MIT

## Setting up for real use: Game Moderation Vendor Failover

The snippet above stays copy-paste simple. Before you ship, a few **required** steps: The details below apply to Game Moderation Vendor Failover.

**Account & key**

**Game Moderation Vendor Failover:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: `https://docs.infrai.cc.`

**Game Moderation Vendor Failover: AI calls & cost**
- **Game Moderation Vendor Failover:** AI is OpenAI-compatible: keep your OpenAI client, just set ``base_url="https://api.infrai.cc/v1"``. ``model:"auto"`` routes to the best/cheapest live vendor; pin ``"deepseek-chat"``/``"gpt-4o-mini"`` when you need to.
- **Game Moderation Vendor Failover:** Every response carries cost/vendor in the extra ``infrai`` field + ``X-Infrai-*`` headers; pick the cheapest model that works and watch ``GET /v1/account/usage``.