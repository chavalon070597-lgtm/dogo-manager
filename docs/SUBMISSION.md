# ContextCon submission checklist

Deadline: **Sunday, January 17, 2027, 9:30 AM PT** (HackerEarth).
Judging weights (from plan): Meko use 30%, impact 25%, technique 20%,
innovation 15%, presentation 10%.

## Done ✅
- [x] Registered on HackerEarth (boss, Jan 1) + Meko account created (free)
- [x] Project code: 3 agents + shared-memory interface (`dogo_manager/`)
- [x] Local demo runs end-to-end, unit tests pass, zero dependencies
- [x] Meko MCP client implemented (tools/list discovery, env-only key)
- [x] README, demo script, fictional data only

## Still needed 🔑
1. **MEKO_API_KEY** — the boss creates it in the Meko portal
   (Settings → API Keys, shown once) and provides it through a secure
   form/vault, **never by chat and never committed**. Then:
   `MEKO_API_KEY=... python3 demo.py --meko` and verify `healthcheck()`.
   Optionally set `MEKO_DATAPACK` to the project's datapack.
2. **GitHub account + public repo** — boss creates the account (guided);
   push this folder; paste repo URL into the HackerEarth submission.
   (Registration also asked for LinkedIn/GitHub URLs — optional fields
   were left blank; add the GitHub URL once it exists.)
3. **Demo video < 5 min** — follow `docs/DEMO_SCRIPT.md`, record Jan 15–16.
4. **Submit on HackerEarth** before Jan 17, 9:30 AM PT: repo link, video
   link, short description (README intro works), theme: marketing /
   shared memory.

## If the key can't be connected in time
The local-memory demo still proves the multi-agent shared-memory design,
but Meko use is 30% of the score — connecting the real key is the single
highest-value remaining step. Do not fake a Meko run.
