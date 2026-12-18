# Research Co-Pilot Lab

Hands-on website for the talk "From Idea to Impact: AI as Your Research Co-Pilot"
(YSAHS Annual Workshop on Research Methodology, 6 January 2027).

Live at https://idea-to-impact.pages.dev (the address on the slides and the QR). It runs as a Cloudflare Pages project: the pages in `public/` plus a small API in `src/worker.js`.

| Page | What it does | Needs an AI key? |
|---|---|---|
| Start | Three quick exercises, the programme questions and the rules for using AI | No |
| AI agent | Plan a question, search PubMed, summarise only what was found, check its own citations | Yes |
| PubMed | Live PubMed search with titles, abstracts and PMIDs | No |
| Prompts | 39 prompts across 9 research stages (role, context, task, output, rules), with Copy and Open-in buttons | No |
| Platforms | International assistants, research tools and Indian platforms | No |
| Add-ons | Browser, Word and reference-manager add-ons | No |
| Skill files | 8 SKILL.md files to download for Claude, ChatGPT or Gemini | No |
| Connect | MCP connectors, chat-with-your-papers (RAG) tools and published skill files, links checked 18 Dec 2026 | No |

## Deploy without a terminal (Cloudflare dashboard)

1. Cloudflare dashboard > Workers & Pages > Create > Pages > Import an existing Git repository
   (on some screens: "Looking to deploy Pages? Get started") > pick this repository.
2. Project name: `idea-to-impact` (this sets the address `idea-to-impact.pages.dev`).
   Production branch: `main`. Framework preset: None. Build command: leave empty.
   Build output directory: `public`. Save and Deploy.
3. Open the project > Settings > Variables and Secrets (Production) and add:
   - `GEMINI_API_KEY` (type: Secret). Make it in Google AI Studio > Get API key.
   - `WORKSHOP_CODE` (Secret, optional): a short word you show on the screen in the hall.
     Only people who know it can use the AI steps.
   - `NCBI_EMAIL` (Text, optional) and `NCBI_API_KEY` (Secret, optional) for PubMed.
4. Deployments > the latest one > Retry deployment, so the key takes effect.
   The site is at `https://idea-to-impact.pages.dev`.

The site works without any key: only the AI agent's steps 1, 3 and 4 switch off,
and the page says so.

## Choosing the AI

- Default: Gemini (`AI_PROVIDER` = `gemini`, model `gemini-3.5-flash-lite`).
  Google's free tier costs nothing, but Google may use free-tier prompts to improve its
  products, and the free tier limits requests per minute. With 60 people pressing the
  button together, some will see "busy, wait 30 seconds". Turning on billing for the key
  removes most of that, at a small cost per use.
- Claude: set `AI_PROVIDER` = `anthropic` and add `ANTHROPIC_API_KEY` (Secret).
  Optional `ANTHROPIC_MODEL` (default `claude-haiku-5-5`).
- Set a spending limit wherever you add billing.

## Safety built in

- Workshop code (optional) keeps the AI steps for people in the hall.
- Questions with email addresses, Aadhaar numbers, or digit runs of 10 or more (phone numbers and longer IDs) are refused. A PMID (7 or 8 digits) is allowed.
- Questions are capped at 600 characters and at most 10 PubMed records are summarised.
- The plan step follows the skill-file rules: it does not call a question novel, it does not use PCC for a primary study, and it does not recommend a trial when funding and supervision are not stated.
- The citation check is code. It compares PMIDs in the summary with the PMIDs PubMed returned. The model's own verdict is discarded.
- Nothing is stored: no database, no logs kept by the site.

## Edit the content

The pages are generated. Edit `data_platforms.py`, `data_prompts.py` or `skills_src/*/SKILL.md`,
then run `python3 build_site.py` to rebuild `public/`.
