# Demo video script (< 5 minutes)

**Format:** boss on camera (phone is fine) + screen recording of `demo.py`.
Record Jan 15–16; submit before **Jan 17, 2027, 9:30 AM PT**.

## 0:00–0:45 — The boss tells the problem (Spanish, his words)
- "Soy artista independiente. Saqué dos rolas y de repente eran cinco
  plataformas, pendientes por todos lados, y cada herramienta se olvida de
  todo. Yo no programo. Mi dogo sí."
- Show the chaos: platforms, pitch, Canvas, fan comments.

## 0:45–1:15 — The idea
- Three agents, one shared memory in Meko. Diagram from README.
- Golden rule: "Nada se publica sin mi visto bueno."

## 1:15–3:30 — Live demo (`python3 demo.py --meko`)
1. Release agent learns launch facts (date, platforms, Canvas pending).
2. Fan agent learns the chorus is what people love; María already answered.
3. No-repeat check returns `True` — the system remembers.
4. Promo agent drafts the post using **both** memories; show the decision
   trace listing exactly which memories justified it.
5. Approval gate: draft stops, boss approves on camera. Nothing auto-posts.
6. Token estimate: retrieved context vs. full memory dump.

## 3:30–4:30 — Why Meko / why it matters
- Memory lives outside any single model/tool; any agent can read/write the
  same datapack. Decision traces prove what the agents did and why.
- Same pattern fits Latino sellers, small shops, anyone juggling customers.

## 4:30–5:00 — Close
- Boss: "El jefe pone el problema, el dogo programa. DOGO MANAGER:
  agentes que recuerdan, pa' que tú no repitas. Vamos por más 👽🦾"
- Repo link + team credits on screen.

## Recording checklist
- [ ] Fictional data only on screen (El Ficticio) — no real accounts/keys
- [ ] API key never visible; terminal env already exported before recording
- [ ] Captions in Spanish + English subtitles if time allows
- [ ] Under 5:00 total; export MP4, upload, paste link in HackerEarth form
