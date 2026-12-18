"""Builds the static pages of the Research Co-Pilot Lab into ./public.
Run: python3 build_site.py
"""
import html, json, os, shutil, zipfile
from data_platforms import GENERAL, RESEARCH, INDIAN, NOTE_INDIAN, ADDONS
from data_prompts import STAGES

ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(ROOT, "public")
E = html.escape
CHECKED = "Checked 18 December 2026. Tools change quickly: check before you rely on one."

NAV = [
    ("index.html", "Start"),
    ("agent.html", "AI agent"),
    ("pubmed.html", "PubMed"),
    ("prompts.html", "Prompts"),
    ("platforms.html", "Platforms"),
    ("addons.html", "Add-ons"),
    ("skills.html", "Skill files"),
]


def page(fname, title, body, scripts=()):
    nav = "".join(
        f'<a href="{h}"{" class=\"on\"" if h == fname else ""}>{E(t)}</a>' for h, t in NAV
    )
    js = "".join(f'<script src="js/{s}"></script>' for s in ("app.js",) + tuple(scripts))
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} | Research Co-Pilot Lab</title>
<meta name="description" content="Hands-on AI tools, prompts and skill files for research: YSAHS Annual Workshop on Research Methodology, 6 January 2027.">
<link rel="stylesheet" href="css/style.css">
</head>
<body>
<header class="top">
  <div class="wrap bar">
    <a class="brand" href="index.html"><span class="dot">AI</span> Research Co-Pilot Lab</a>
    <button class="menu" aria-label="Menu" onclick="document.body.classList.toggle('navopen')">Menu</button>
  </div>
  <nav class="wrap nav">{nav}</nav>
</header>
<main class="wrap">
{body}
</main>
<footer class="foot">
  <div class="wrap">
    <p><strong>From Idea to Impact: AI as Your Research Co-Pilot.</strong> Hemaraja Nayaka S, Associate Professor, Department of Audiology and Speech-Language Pathology, Yenepoya Medical College Hospital. Annual Workshop on Research Methodology, Scientific Review Board, YSAHS, 6 January 2027.</p>
    <p class="small">Three habits: <b>Verify</b> every reference and number. <b>De-identify</b>: never enter patient or personal data. <b>Disclose</b> how you used AI.</p>
  </div>
</footer>
{js}
</body>
</html>
"""
    with open(os.path.join(PUB, fname), "w", encoding="utf-8") as f:
        f.write(doc)


def tool_cards(items):
    out = []
    for name, maker, url, cost, good, example, caution in items:
        out.append(f"""<article class="card tool" data-text="{E((name+' '+maker+' '+good+' '+example).lower())}">
  <div class="tool-head"><h3><a href="{E(url)}" target="_blank" rel="noopener">{E(name)}</a></h3><span class="tag">{E(cost)}</span></div>
  <p class="maker">{E(maker)}</p>
  <p><b>Good for:</b> {E(good)}</p>
  <p><b>Try:</b> {E(example)}</p>
  <p class="warn"><b>Watch out:</b> {E(caution)}</p>
</article>""")
    return '<div class="grid">' + "\n".join(out) + "</div>"


def build_index():
    body = """
<section class="hero">
  <p class="kicker">YSAHS Annual Workshop on Research Methodology · 6 January 2027</p>
  <h1>From Idea to Impact: AI as Your Research Co-Pilot</h1>
  <p class="lead">Everything from the session in one place: a live research agent, a PubMed search box, a prompt library for every stage of research, AI platforms from India and abroad, add-ons, and skill files you can load into Claude, ChatGPT or Gemini.</p>
  <div class="cta"><a class="btn primary" href="agent.html">Try the research agent</a><a class="btn" href="prompts.html">Open the prompt library</a></div>
</section>

<section>
  <h2>Hands-on: three exercises (15 minutes)</h2>
  <div class="grid three">
    <article class="card step"><span class="num">1</span><h3>Question to search</h3><p>Open the <a href="agent.html">AI agent</a>. Type an idea from your own stream, for example <i>"waiting time in the OPD of a tertiary hospital"</i> (MHA) or <i>"anaemia in adolescent girls in Dakshina Kannada"</i> (MPH). Watch it build a PICO and a PubMed search, then search PubMed live.</p></article>
    <article class="card step"><span class="num">2</span><h3>Check the agent</h3><p>Open two PMIDs from the agent's table on PubMed. Does the abstract say what the table says? The agent checks its own citations. You still check the facts.</p></article>
    <article class="card step"><span class="num">3</span><h3>Make it yours</h3><p>Pick one prompt from the <a href="prompts.html">library</a>, replace the parts in [square brackets] with your topic, and run it in any AI tool. Then load a <a href="skills.html">skill file</a> and run it again. Compare the answers.</p></article>
  </div>
</section>

<section>
  <h2>How this fits the two days</h2>
  <div class="grid">
    <article class="card"><h3>Day 1</h3><p>Aims, objectives and hypothesis; research ethics; literature search and library e-resources. Here: the agent and prompts help you sharpen a question and draft a search, and the ethics prompts help you prepare documents. The library session tells you what Yenepoya subscribes to: use that first.</p></article>
    <article class="card"><h3>Day 2</h3><p>Research approaches; common statistical tests; proposal writing. Here: prompts for choosing a design and a test, writing analysis code, and drafting each part of a proposal. Your statistician and guide still check every choice.</p></article>
  </div>
</section>

<section class="card rules">
  <h2>Rules for using AI in research</h2>
  <ol>
    <li><b>Verify.</b> Open every reference in PubMed. Re-check every number and every statistical result.</li>
    <li><b>De-identify.</b> No patient names, hospital numbers, phone numbers, photographs or ID numbers in any AI tool. Use synthetic data to practise.</li>
    <li><b>Disclose.</b> Say which tools you used and for what, as ICMJE and your journal require. AI is never an author.</li>
    <li><b>Stay the author.</b> You must be able to explain and defend every sentence and every choice.</li>
  </ol>
  <p><a href="sample_dialysis_fatigue.csv" download>Download the synthetic practice dataset (CSV)</a> · no real patients.</p>
</section>
"""
    page("index.html", "Start", body)


def build_agent():
    body = """
<section class="hero small">
  <h1>Research agent</h1>
  <p class="lead">An agent is AI that works in steps and uses tools. This one plans a question, searches PubMed for real records, summarises only what it found, and then checks its own citations.</p>
</section>
<div id="agent-off" class="card warn-box" hidden>The AI steps are switched off on this site right now. You can still run step 2 on the <a href="pubmed.html">PubMed page</a>, and use the <a href="prompts.html">prompt library</a> in any AI tool.</div>
<section class="card">
  <label for="q"><b>Your research idea</b> (no patient or personal data)</label>
  <textarea id="q" rows="3" maxlength="600" placeholder="e.g. Does a WhatsApp reminder improve follow-up visits after cataract surgery?"></textarea>
  <div class="row">
    <input id="code" type="text" placeholder="Workshop code (shown on screen)" hidden>
    <button id="run" class="btn primary">Run the agent</button>
  </div>
  <p class="small">Examples: <a href="#" class="ex">Prevalence of hypertension among fishermen in coastal Karnataka</a> · <a href="#" class="ex">Effect of a discharge-process redesign on discharge time in a tertiary hospital</a> · <a href="#" class="ex">Exercise during haemodialysis and fatigue</a></p>
</section>

<ol class="steps">
  <li id="s1"><h3>Step 1 · Plan <span class="state"></span></h3><div class="out"></div></li>
  <li id="s2"><h3>Step 2 · Search PubMed (a tool, no AI) <span class="state"></span></h3><div class="out"></div></li>
  <li id="s3"><h3>Step 3 · Summarise only what was found <span class="state"></span></h3><div class="out"></div></li>
  <li id="s4"><h3>Step 4 · Check its own citations <span class="state"></span></h3><div class="out"></div></li>
</ol>
<p class="small">The AI steps run on a shared key for this workshop. Use it for learning, not for your final work. Your own search, reading and appraisal are what go into your thesis.</p>
"""
    page("agent.html", "AI agent", body, ("agent.js",))


def build_pubmed():
    body = """
<section class="hero small">
  <h1>Live PubMed search</h1>
  <p class="lead">Paste a search string (from the agent, a prompt, or your own) and see the real records with their PMIDs. Free, no AI involved.</p>
</section>
<section class="card">
  <label for="pq"><b>Search string</b></label>
  <textarea id="pq" rows="3" placeholder='e.g. ("Renal Dialysis"[Mesh] OR haemodialysis[tiab] OR hemodialysis[tiab]) AND (exercise[tiab] OR "Exercise Therapy"[Mesh]) AND fatigue[tiab]'></textarea>
  <div class="row"><select id="pn"><option>5</option><option selected>8</option><option>10</option></select><button id="prun" class="btn primary">Search PubMed</button><a id="popen" class="btn" target="_blank" rel="noopener" href="https://pubmed.ncbi.nlm.nih.gov">Open in PubMed</a></div>
</section>
<div id="pout"></div>
"""
    page("pubmed.html", "PubMed", body, ("pubmed.js",))


def build_prompts():
    toc = " · ".join(f'<a href="#{sid}">{E(t)}</a>' for sid, t, _ in STAGES)
    parts = []
    n = 0
    for sid, title, items in STAGES:
        cards = []
        for (t, stream, prompt, check) in items:
            n += 1
            cards.append(f"""<article class="card prompt" data-text="{E((t+' '+stream+' '+prompt).lower())}">
  <div class="tool-head"><h3>{E(t)}</h3><span class="tag">{E(stream)}</span></div>
  <pre class="ptext">{E(prompt)}</pre>
  <div class="row actions"><button class="btn copy">Copy</button><a class="btn open" data-to="chatgpt">ChatGPT</a><a class="btn open" data-to="claude">Claude</a><a class="btn open" data-to="perplexity">Perplexity</a></div>
  <p class="warn"><b>Your check:</b> {E(check)}</p>
</article>""")
        parts.append(f'<section id="{sid}"><h2>{E(title)}</h2><div class="grid">{"".join(cards)}</div></section>')
    body = f"""
<section class="hero small">
  <h1>Prompt library</h1>
  <p class="lead">{n} prompts for every stage of research. Replace the parts in [square brackets] with your own topic. A good prompt gives a role, context, the task, the format you want, and limits.</p>
  <input id="filter" type="search" placeholder="Filter prompts, e.g. sample size, MPH, consent">
  <p class="small toc">{toc}</p>
</section>
{''.join(parts)}
"""
    page("prompts.html", "Prompts", body)


def build_platforms():
    body = f"""
<section class="hero small">
  <h1>AI platforms</h1>
  <p class="lead">General assistants, research tools and Indian platforms, each with one research example. {E(CHECKED)}</p>
  <input id="filter" type="search" placeholder="Filter, e.g. Kannada, PDF, free">
  <p class="small toc"><a href="#general">International assistants</a> · <a href="#research">Research tools</a> · <a href="#indian">Indian platforms</a></p>
</section>
<section id="general"><h2>International general assistants</h2>{tool_cards(GENERAL)}</section>
<section id="research"><h2>Research-specific tools</h2>{tool_cards(RESEARCH)}</section>
<section id="indian"><h2>Indian platforms</h2><p class="card warn-box">{E(NOTE_INDIAN)}</p>{tool_cards(INDIAN)}</section>
"""
    page("platforms.html", "Platforms", body)


def build_addons():
    cards = []
    for name, where, url, what, example in ADDONS:
        cards.append(f"""<article class="card tool" data-text="{E((name+' '+where+' '+what).lower())}">
  <div class="tool-head"><h3><a href="{E(url)}" target="_blank" rel="noopener">{E(name)}</a></h3></div>
  <p class="maker">{E(where)}</p>
  <p><b>Adds:</b> {E(what)}</p>
  <p><b>Try:</b> {E(example)}</p>
</article>""")
    body = f"""
<section class="hero small">
  <h1>Add-ons, extensions and plugins</h1>
  <p class="lead">Small tools that bring AI and references into the places you already work: your browser, Word, Google Docs and your reference manager. Install only from the official store or site, and read what each one can see.</p>
</section>
<div class="grid">{''.join(cards)}</div>
<p class="small">{E(CHECKED)}</p>
"""
    page("addons.html", "Add-ons", body)


def build_skills():
    src = os.path.join(ROOT, "skills_src")
    names = sorted(os.listdir(src))
    dest = os.path.join(PUB, "skills")
    os.makedirs(dest, exist_ok=True)
    allzip = zipfile.ZipFile(os.path.join(dest, "all-research-skills.zip"), "w", zipfile.ZIP_DEFLATED)
    cards = []
    for nm in names:
        md = os.path.join(src, nm, "SKILL.md")
        text = open(md, encoding="utf-8").read()
        desc = text.split("description:", 1)[1].split("\n", 1)[0].strip()
        shutil.copy(md, os.path.join(dest, nm + ".md"))
        with zipfile.ZipFile(os.path.join(dest, nm + ".zip"), "w", zipfile.ZIP_DEFLATED) as z:
            z.write(md, f"{nm}/SKILL.md")
        allzip.write(md, f"{nm}/SKILL.md")
        cards.append(f"""<article class="card tool">
  <h3>{E(nm)}</h3>
  <p>{E(desc)}</p>
  <div class="row"><a class="btn" href="skills/{nm}.md" target="_blank">Read</a><a class="btn" href="skills/{nm}.zip" download>Download for Claude</a><button class="btn copyfile" data-file="skills/{nm}.md">Copy text</button></div>
</article>""")
    allzip.close()
    body = f"""
<section class="hero small">
  <h1>Research skill files</h1>
  <p class="lead">A skill is a set of instructions saved as a SKILL.md file, so the AI follows the same research rules every time. Skills follow an open standard (agentskills.io), and the same text works as instructions in ChatGPT and Gemini.</p>
  <div class="cta"><a class="btn primary" href="skills/all-research-skills.zip" download>Download all {len(names)} skills</a></div>
</section>
<section class="card">
  <h2>How to use them</h2>
  <ul>
    <li><b>Claude:</b> download a skill's zip, then upload it under Settings, Capabilities, Skills (where your plan offers Skills). Or paste the text into a Project's instructions.</li>
    <li><b>ChatGPT:</b> paste the text into a Project's instructions or a custom GPT's instructions.</li>
    <li><b>Gemini:</b> paste the text into a Gem's instructions.</li>
    <li><b>Any chat:</b> paste the text at the start of a new conversation, then ask your question.</li>
  </ul>
  <p class="small">Edit them freely for your department. Keep the rules sections: they stop the AI from inventing references and data.</p>
</section>
<div class="grid">{''.join(cards)}</div>
"""
    page("skills.html", "Skill files", body)


def main():
    os.makedirs(PUB, exist_ok=True)
    build_index()
    build_agent()
    build_pubmed()
    build_prompts()
    build_platforms()
    build_addons()
    build_skills()
    print("built", sorted(os.listdir(PUB)))


if __name__ == "__main__":
    main()
