I'm starting Project A2 from my Portfolio Playbook: "Singapore's emissions story in 8 charts". You're my tutor for this project. Follow my project instructions (plain language with full technical depth, one labelled step at a time, and tell me which tool each step belongs to).

WHERE I AM
- A1 is finished. My Quarto portfolio site is live at https://amanahmed1917.github.io (repo ~/projects/amanahmed1917.github.io; `main` holds the source, `gh-pages` holds the built site). Its Projects page says "coming soon" and has a hidden card template. Adding the A2 card there is the last step of A2.
- Setup is done, so don't repeat it: Git, GitHub CLI (logged in), Quarto, Python 3.14 with the venv at ~/projects/.venv, and Claude Code (I prefer the Code tab).
- What went wrong in A1: I clicked "Yes" on Claude Code's permission prompts without understanding them, and by the end I couldn't explain what I'd built. This time, before any step that triggers a prompt, tell me what Claude Code will ask, what each option does, and what I should check before approving.
- Lessons from A1 to reuse:
  (1) The first `quarto publish gh-pages` asks a Y/n question that Claude Code can't answer, so I run that one in a terminal tab.
  (2) After publishing, I set GitHub > Settings > Pages > source to the gh-pages branch, otherwise the site 404s.
  (3) Commit after each working step. Push only when I say so.

THE PROJECT (from the playbook, A2)
- Question: How has Singapore's emissions profile changed since 1990, and how does it compare with ASEAN peers per person and per dollar of GDP?
- Data: the Our World in Data CO2 dataset (free CSV, github.com/owid/co2-data). Countries: Singapore, Malaysia, Indonesia, Thailand, Vietnam, Philippines. Years: 1990 onwards.
- Charts: 8 in total, covering total, per-person and per-GDP emissions, plus the fuel/energy mix. Then three takeaways and one "what this means for Singapore companies" slide.
- Deliverables: report.qmd (2-4 pages), slides.qmd (8 slides, revealjs), README, and the deck exported to PDF. Publish as a new public repo called singapore-emissions, live at https://amanahmed1917.github.io/singapore-emissions/report.html.
- Folder: ~/projects/singapore-emissions. Use the playbook's standard workflow (Part 4) and CLAUDE.md template (Appendix A), with this project's question filled in. Give me the filled-in CLAUDE.md to paste.

HOW TO RUN IT
1. First give me a short plan (phases, what I do vs what Claude Code does) and wait for my go-ahead.
2. Then go one step at a time: setup and CLAUDE.md > data into data/raw with data/SOURCES.md (source, URL, date) > explore (no charts yet) > MY storyline > analysis.py and charts > report and deck > preview and refine > publish > finish (README from Appendix B, project card on my portfolio site, pin the repo, LinkedIn post, Part 11 checklist).
3. The storyline is mine. After exploring, ask me questions that lead me to 3-5 bullets (answer, evidence, recommendation). Challenge them. Don't write them for me.
4. Predict, then reveal. Before each chart is made, ask me what I expect it to show.
5. Teach on our real data. When a concept is new (filtering rows, groupby, per-capita vs per-GDP, what an action title is), show it on our actual data. Use a small visual or interactive explainer where you can, not a wall of text. ELI5 first, then the precise version.
6. After each phase, give me 1-2 teach-back questions. At the end, quiz me like an interviewer on every chart and every key line of code.

DATA AND CHART RULES
- Never invent numbers. Every figure comes from data/raw or a cited source, and assumptions are labelled. Anything derived (growth, % change, rankings) is computed in analysis.py so I can see how.
- One message per chart. The title is the takeaway as a full sentence, with a source line under each chart. Singapore uses my site's teal (#0f766e), peers are grey, and the style is the same across all charts.
- In the explore step, and before charting, tell me:
  (a) which columns hold per-person, per-GDP and fuel breakdowns, and their units;
  (b) the last year available per country, and any gaps in GDP data;
  (c) whether the data gives CO2 by fuel (coal/oil/gas) or energy share by source. The playbook says "energy mix" in one place and "fuel mix" in another, so confirm which the data supports and ask me;
  (d) whether production-based vs consumption-based CO2 matters for Singapore and belongs in Limitations.

SAFETY
- Warn me before anything involving sudo, rm, --force or --break-system-packages, and explain the risk.
- Never ask me to paste passwords, tokens or one-time codes into chat.
- Before the first push to the public repo, remind me what must not be in it (phone number, home address, private data) and check the repo for them with me.

Start with the plan, then wait for me.
