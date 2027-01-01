# DOGO MANAGER 🐕👽

**Agents that remember, so the artist doesn't have to repeat himself.**
Built for **ContextCon: Remember Everything** (HackerEarth × YugabyteDB),
submission due **Sunday, January 17, 2027, 9:30 AM PT**.

## The problem (real, lived by the boss)

An independent Latino artist releases two singles and suddenly juggles five
platforms: release dates, editorial pitch, Canvas, fan comments, promo posts.
Every tool forgets. Every assistant starts from zero. The artist repeats
himself all day.

## The idea

Three agents, **one shared memory in Meko** (YugabyteDB's context engine):

| Agent | Learns | Example |
|---|---|---|
| 🎵 Release agent | dates, pitch, Canvas, per-platform to-dos | "Canvas still pending on Spotify" |
| 💬 Fan agent | what each fan liked, what was already answered | "María already asked about the live date" |
| 📣 Promo agent | builds the post from what the other two learned | draft + decision trace |

**Golden rule:** nothing is published without the boss's approval, and every
decision leaves a trace explaining which memories justified it.

## Run the demo (no key needed)

```bash
python3 demo.py
python3 -m unittest discover -s tests -v
```

The demo uses a fictional artist ("El Ficticio") and invented data only.
It shows the promo agent writing a post from the other agents' memories,
the no-repeat-answers check, the decision trace, and a token estimate of
retrieved context vs. dumping the whole memory.

## Connect real Meko shared memory

Meko is reached over its MCP endpoint. The account owner creates the key in
the Meko portal (**Settings → API Keys**); it is shown once and must never
be committed to this repo.

```bash
cp .env.example .env   # then fill MEKO_API_KEY locally (git-ignored)
export MEKO_API_KEY=...        # from the portal, never hard-coded
python3 demo.py --meko
```

Optional: `MEKO_MCP_URL` (default `https://mcp.mekodata.ai/mcp`) and
`MEKO_DATAPACK` to scope memories to one datapack. The client discovers the
server's tools with `tools/list` at runtime and maps add/search operations
onto them, so it tolerates tool-name variations.

> **Status:** code and local demo are complete and tested. The live Meko run
> is pending only the owner's API key (see `docs/SUBMISSION.md`).

## Layout

```
dogo_manager/
  memory.py   LocalMemory (JSON) + MekoMemory (MCP over HTTP, env key)
  agents.py   ReleaseAgent, FanAgent, PromoAgent, DogoManager
demo.py       end-to-end demo script
tests/        unit tests (stdlib unittest, zero dependencies)
docs/
  DEMO_SCRIPT.md   <5-minute video script (boss presents, dogo demos)
  SUBMISSION.md    HackerEarth checklist + what's still needed
```

Zero third-party dependencies: Python 3.10+ standard library only.

## Team

- **The boss** — independent artist; owns the problem, approves everything,
  presents the story. Programs: zero, by design.
- **His dogo** — the AI assistant that wrote this code with him.

*Hecha en español, con memoria compartida. Vamos por más 👽🦾*
