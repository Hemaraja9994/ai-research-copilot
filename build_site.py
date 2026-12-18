"""Builds the static pages of the Research Co-Pilot Lab into ./public.
Run: python3 build_site.py
"""
import html, json, os, re, shutil, zipfile
from urllib.parse import quote
from data_platforms import GENERAL, RESEARCH, INDIAN, NOTE_INDIAN, DEEPMIND, NOTE_DEEPMIND, ADDONS
from data_prompts import STAGES, COUNT as PROMPT_COUNT, render as render_prompt
import data_connect as CX
import card_data as CARD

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
    ("connect.html", "Connect"),
]


ICONS = {
    # Simple line icons drawn for this site (48 x 48, stroke only).
    "agent": '<rect x="10" y="14" width="28" height="22" rx="6"/><circle cx="19" cy="25" r="2.5"/><circle cx="29" cy="25" r="2.5"/><path d="M24 14V8M20 8h8M6 23v6M42 23v6M19 31h10"/>',
    "search": '<circle cx="21" cy="21" r="12"/><path d="M30 30l11 11M15 21a6 6 0 0 1 6-6"/>',
    "prompt": '<path d="M8 10h32v22H22l-9 7v-7H8z"/><path d="M15 18h18M15 24h12"/>',
    "globe": '<circle cx="24" cy="24" r="16"/><ellipse cx="24" cy="24" rx="7" ry="16"/><path d="M8 24h32M11 15h26M11 33h26"/>',
    "plug": '<path d="M18 6v9M30 6v9M13 15h22v7a11 11 0 0 1-22 0z"/><path d="M24 33v9"/>',
    "file": '<path d="M12 6h17l9 9v27H12z"/><path d="M29 6v9h9M18 24h14M18 30h14M18 36h9"/>',
    "check": '<circle cx="24" cy="24" r="16"/><path d="M16 24l6 6 11-12"/>',
    "shield": '<path d="M24 6l15 6v11c0 9-6 16-15 19C15 39 9 32 9 23V12z"/><path d="M18 24h12"/>',
    "pen": '<path d="M10 38l4-12L32 8l8 8-18 18z"/><path d="M28 12l8 8M10 38l12-4"/>',
    "phone": '<path d="M14 7h7l3 9-5 3a24 24 0 0 0 10 10l3-5 9 3v7a4 4 0 0 1-4 4C21 38 10 27 10 11a4 4 0 0 1 4-4z"/>',
    "link": '<path d="M20 28l8-8M18 22l-5 5a6 6 0 0 0 8 8l5-5M30 26l5-5a6 6 0 0 0-8-8l-5 5"/>',
    "id": '<rect x="7" y="11" width="34" height="26" rx="4"/><circle cx="18" cy="22" r="4"/><path d="M12 31c1-4 11-4 12 0M28 20h8M28 26h6"/>',
    "spark": '<path d="M24 6v8M24 34v8M6 24h8M34 24h8M11 11l6 6M31 31l6 6M37 11l-6 6M17 31l-6 6"/><circle cx="24" cy="24" r="4"/>',
}


def icon(name, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 48 48" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'


def page(fname, title, body, scripts=()):
    nav = "".join(
        '<a href="%s"%s>%s</a>' % (h, ' class="on"' if h == fname else "", E(t)) for h, t in NAV
    )
    js = "".join(f'<script src="js/{s}"></script>' for s in ("app.js", "ui.js") + tuple(scripts))
    # The first <section class="hero..."> becomes a full-width banner above the page.
    banner = ""
    m = re.match(r'\s*(<section class="hero[^"]*">.*?</section>)', body, re.S)
    if m:
        banner = m.group(1)
        body = body[m.end():]
    is_home = fname == "index.html"
    links = "".join(f'<li><a href="{h}">{E(t)}</a></li>' for h, t in NAV)
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} | From Idea to Impact</title>
<meta name="description" content="Hands-on AI tools, a research agent, prompts and skill files for faculty and students doing research.">
<meta name="theme-color" content="#12284a">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700&family=Inter:wght@400;500;600&display=swap">
<link rel="stylesheet" href="css/style.css">
</head>
<body class="{'home' if is_home else 'inner'}">
<div class="strip"><div class="wrap">
  <span>{icon("spark", "sico")} AI research co-pilot for faculty and students</span>
  <span class="strip-r">{icon("check", "sico")} Free to use &middot; no sign-up</span>
</div></div>
<header class="top" id="top">
  <div class="wrap"><div class="bar">
    <a class="brand" href="index.html"><span class="mark">{icon("spark", "mico")}</span><span class="bname">Idea to Impact<small>AI research co-pilot</small></span></a>
    <nav class="nav" aria-label="Main">{nav}</nav>
    <a class="btn yellow navcta" href="agent.html">Try the agent <span class="arr">&rarr;</span></a>
    <button class="menu" aria-label="Menu" aria-expanded="false"><span></span><span></span><span></span></button>
  </div></div>
</header>
<div class="banner{' banner-home' if is_home else ''}"><div class="wrap">{banner}</div></div>
<main class="wrap">
{body}
</main>
<section class="ctaband">
  <div class="wrap">
    <div class="cta-ico">{icon("spark")}</div>
    <h2>Bring a research question.<br>Leave with a plan you can check.</h2>
    <a class="btn yellow" href="agent.html">Run the research agent <span class="arr">&rarr;</span></a>
  </div>
</section>
<footer class="foot">
  <div class="wrap cols">
    <div>
      <h3>Pages</h3>
      <ul class="flinks">{links}</ul>
    </div>
    <div>
      <h3>Three habits</h3>
      <ul class="habits">
        <li>{icon("check", "fico")}<span><b>Verify</b> every reference and number.</span></li>
        <li>{icon("shield", "fico")}<span><b>De-identify:</b> never enter patient or personal data.</span></li>
        <li>{icon("pen", "fico")}<span><b>Disclose</b> how you used AI.</span></li>
      </ul>
    </div>
    <div id="contact">
      <h3>Technical help</h3>
      <p><strong>Mr. Hemaraja Nayaka S</strong><br>Associate Professor &middot; MSc (SLP), Dip. in HA &amp; ET (AIISH), PGDBEME<br>Dept. of Audiology &amp; Speech-Language Pathology, Yenepoya Medical College Hospital, Mangaluru</p>
      <ul class="habits contact">
        <li>{icon("phone", "fico")}<span>T: <a href="tel:+918242204667">0824-2204667</a> (Ext 2229)</span></li>
        <li>{icon("id", "fico")}<span>RCI: A30294 &middot; ISHA: L-13072161</span></li>
        <li>{icon("link", "fico")}<span><a href="https://s.hemarajanayaka.workers.dev/" target="_blank" rel="noopener">Personal website</a> &middot; <a href="https://orcid.org/0000-0002-4634-6758" target="_blank" rel="noopener">ORCID</a> &middot; <a href="https://github.com/Hemaraja9994" target="_blank" rel="noopener">GitHub</a></span></li>
      </ul>
    </div>
  </div>
</footer>
<a class="totop" href="#top" aria-label="Back to top">&uarr;</a>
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



PROGRAMMES = [
    ("MPH", "How common is hypertension among fishermen in coastal Karnataka?", "33"),
    ("MPH", "What drives anaemia in adolescent girls in India?", "2,011"),
    ("MHA", "Does redesigning the discharge process cut discharge delays?", "437"),
    ("MHA", "Why do nurses leave hospitals in India?", "5"),
    ("Clinical Psychology", "Does an app-based CBT programme reduce anxiety in university students?", "47"),
    ("Optometry", "Is screen time linked to myopia in school children?", "177"),
    ("Respiratory Therapy", "Is high-flow nasal oxygen as good as non-invasive ventilation after extubation?", "250"),
    ("Renal Dialysis Technology", "Does exercise during haemodialysis reduce fatigue?", "46"),
    ("Medical Imaging Technology", "Can deep learning detect pneumonia on chest X-rays as well as radiologists?", "99"),
    ("Occupational Therapy", "Does constraint-induced movement therapy improve upper-limb function after stroke?", "443"),
    ("Cardiovascular Technology", "Can an AI-read ECG detect left ventricular systolic dysfunction?", "228"),
    ("Anaesthesia and OT Technology", "Does video laryngoscopy improve first-pass intubation success?", "144"),
    ("Medical Laboratory Technology", "How accurate is point-of-care HbA1c against laboratory HPLC?", "16"),
    ("Neuroscience Technology", "How accurate is automated seizure detection on EEG?", "326"),
]

CHECKS = [
    ("EQUATOR Network", "https://www.equator-network.org/", "Which reporting guideline: STROBE, CONSORT, STARD, PRISMA, COREQ, SQUIRE"),
    ("Think. Check. Submit.", "https://thinkchecksubmit.org/", "Before you submit, not after a journal emails you"),
    ("JANE", "https://jane.biosemantics.org/", "Journals that have published similar PubMed papers"),
    ("Master Journal List", "https://mjl.clarivate.com/", "Is it really in Web of Science?"),
    ("Scopus Sources", "https://www.scopus.com/sources", "Is it really in Scopus?"),
    ("DOAJ", "https://doaj.org/", "Is this open-access journal listed?"),
    ("Hijacked Journal Checker", "https://retractionwatch.com/the-retraction-watch-hijacked-journal-checker/", "A cloned site can copy a real journal's name"),
    ("NLM Catalog", "https://www.ncbi.nlm.nih.gov/nlmcatalog", "Is it really in MEDLINE?"),
    ("CTRI", "https://ctri.nic.in/", "Register a trial before the first participant"),
    ("ORCID", "https://orcid.org/", "One researcher ID, free"),
    ("Shodhganga", "https://shodhganga.inflibnet.ac.in/", "Indian theses, for the novelty check the agent will not make"),
    ("PubMed", "https://pubmed.ncbi.nlm.nih.gov/", "The record you check every AI citation against"),
]


def workshop_blocks():
    rows = "".join(
        f'<tr><td>{E(prog)}</td><td><a href="agent.html?q={quote(q)}">{E(q)}</a></td><td>{E(n)}</td></tr>'
        for prog, q, n in PROGRAMMES
    )
    links = "".join(
        f'<li><a href="{E(url)}" target="_blank" rel="noopener">{E(name)}</a> <span class="small">{E(why)}</span></li>'
        for name, url, why in CHECKS
    )
    return f"""
<section>
  <h2 class="title">Your programme, your question</h2>
  <p>These are the worked examples from the 6 January 2027 session. Tap a question to open it in the agent, or type your own. The last column is a PubMed count from 10 and 18 December 2026, not a fact to cite. Counts change with the exact words. Five records on nurse turnover in India is a gap only after you open the records.</p>
  <div class="tablewrap"><table>
    <tr><th>Programme</th><th>Example question</th><th>PubMed records</th></tr>
    {rows}
  </table></div>
</section>
<section class="card">
  <h2 class="title">Checks to keep beside the AI</h2>
  <p>The agent will not tell you a question is novel, and it will not tell you a journal is indexed. These are the sites from the talk. Open them yourself.</p>
  <ul class="checks">{links}</ul>
  <p>
    <a class="btn line" href="search_log.csv" download>Search log (CSV) <span class="arr">&rarr;</span></a>
    <a class="btn line" href="prompt_log.csv" download>Prompt log for disclosure (CSV) <span class="arr">&rarr;</span></a>
  </p>
  <p class="small">Fill the numbers from your own screen. An AI hit count does not go in the log. UGC-CARE was discontinued in February 2025: follow Yenepoya's current list of approved journals.</p>
</section>
"""


def write_downloads():
    open(os.path.join(PUB, "sample_dialysis_fatigue_codebook.txt"), "w", encoding="utf-8").write(
"""Synthetic dialysis fatigue dataset: codebook
File: sample_dialysis_fatigue.csv (40 rows, 8 columns)
Made-up rows for teaching. No real patients. Do not add this file to a thesis.

Design: 40 adults on maintenance haemodialysis, 20 doing exercise during dialysis
and 20 on usual care, followed for 12 weeks.

Columns
- patient_id: a fake code (P01 to P40). It is not a hospital number.
- age_years: age in completed years.
- sex: F = female, M = male.
- dialysis_vintage_months: months on haemodialysis at the start.
- group: Exercise or Usual care.
- fatigue_baseline: fatigue score at the start, 0 to 52.
- fatigue_12wk: fatigue score at 12 weeks, 0 to 52. Blank = not measured.
- exercise_sessions_attended: exercise sessions attended in 12 weeks. Usual care is 0.

Fatigue score direction: HIGHER = LESS FATIGUE (better). The score is built
like the FACIT-Fatigue scale (0 to 52). So a rise in the exercise arm means
less fatigue. State this direction in your analysis plan before any test.

Two errors are planted on purpose, as a data-cleaning exercise
- P07: age 152 years. Impossible. Check the source form; here it is excluded.
- P18: fatigue_12wk is missing. That is missing data, not a zero.
With both excluded for teaching, 19 patients per group remain.

What to do
Ask the AI to check the data first and list problems by row ID, without
changing anything. Decide the handling yourself and write it in your plan.
Then re-run the test in JASP, jamovi or R. The AI's test is a draft.
"""
    )
    open(os.path.join(PUB, "search_log.csv"), "w", encoding="utf-8").write(
        "database,date_searched,interface,exact_search_string,filters,number_of_results,notes\n"
        "PubMed,YYYY-MM-DD,PubMed Advanced Search,paste the exact string,none,type the count from your screen,delete this example row\n"
    )
    open(os.path.join(PUB, "prompt_log.csv"), "w", encoding="utf-8").write(
        "date,tool_and_version,task,what_you_kept,what_you_checked,what_you_rejected\n"
        "YYYY-MM-DD,name and version,for example a PubMed string,only what you verified,hit count and two PMIDs opened,any novelty claim or extra reference\n"
    )


def build_index():
    tiles = [
        ("agent.html", "agent", "Research agent", "Plans your question, searches PubMed live and checks its own citations."),
        ("pubmed.html", "search", "Live PubMed", "Paste a search string and see real records with their PMIDs."),
        ("prompts.html", "prompt", "Prompt library", f"{PROMPT_COUNT} prompts for nine stages of research, each with a role, blanks, format and rules."),
        ("platforms.html", "globe", "AI platforms", "International assistants, research tools and Indian platforms."),
        ("addons.html", "plug", "Add-ons", "AI and references inside your browser, Word and Google Docs."),
        ("skills.html", "file", "Skill files", "SKILL.md files so the AI follows research rules every time."),
        ("connect.html", "link", "Connect your AI", "Connectors (MCP), chat with your own papers (RAG) and published skill files."),
    ]
    tile_html = "".join(
        f'<a class="tile reveal" href="{h}">{icon(ic)}<h3>{E(t)}</h3><p>{E(d)}</p><span class="more">Open <span class="arr">&rarr;</span></span></a>'
        for h, ic, t, d in tiles
    )
    kicker = "".join(f'<span style="--i:{i}">{"&nbsp;" if ch == " " else E(ch)}</span>' for i, ch in enumerate("For faculty and students"))
    body = f"""
<section class="hero">
  <div class="hero-text">
    <p class="kicker" aria-label="For faculty and students">{kicker}</p>
    <h1>From idea to impact: AI as your research co-pilot</h1>
    <div class="cta"><a class="btn yellow" href="agent.html">Try the research agent <span class="arr">&rarr;</span></a><a class="btn ghost" href="prompts.html">Open the prompts <span class="arr">&rarr;</span></a></div>
  </div>
  <div class="hero-side">
    <p class="lead">A live research agent, a PubMed search box, prompts for every stage of research, AI platforms from India and abroad, add-ons and skill files, all in one place.</p>
    <div class="callrow"><span class="callico">{icon("agent", "cico")}</span><span><small>Hands-on research lab</small><b>Plan, search, summarise, verify</b></span></div>
  </div>
</section>

<section class="infotiles">
  <div class="itile t-grey reveal"><div class="ihead"><h3>Open to all</h3>{icon("spark", "tico")}</div><p>Free for faculty and students to try any time, on a phone or a laptop. No account needed.</p></div>
  <div class="itile t-blue reveal"><div class="ihead"><h3>Who it is for</h3>{icon("globe", "tico")}</div><p>Faculty, PG and UG students in allied health, MPH, MHA and related programmes. No coding needed.</p></div>
  <div class="itile t-yellow reveal"><div class="ihead"><h3>How to start</h3>{icon("pen", "tico")}</div><p>Take one research idea from your own work, run it through the agent, then check what it found.</p></div>
</section>

<section class="split">
  <blockquote class="quote reveal">
    <p>The tool can draft, search and summarise. Only you can check it, sign it and defend it.</p>
    <footer><span class="sig">Verify &middot; De-identify &middot; Disclose</span><span class="role">three habits for using AI in research</span></footer>
  </blockquote>
  <div class="split-main">
    <h2 class="title">Everything you need, in one place</h2>
    <div class="tiles">{tile_html}</div>
  </div>
</section>

<section class="band-grey">
  <h2 class="title center">Get started: three quick exercises</h2>
  <div class="grid three">
    <article class="card step reveal"><span class="num">01</span><h3>Question to search</h3><p>Open the <a href="agent.html">AI agent</a>. Type an idea from your own stream, for example <i>"waiting time in the OPD of a tertiary hospital"</i> (MHA) or <i>"anaemia in adolescent girls in Dakshina Kannada"</i> (MPH). Watch it build a PICO and a PubMed search, then search PubMed live.</p></article>
    <article class="card step reveal"><span class="num">02</span><h3>Check the agent</h3><p>Open two PMIDs from the agent's table on PubMed. Does the abstract say what the table says? The agent checks its own citations. You still check the facts. Then save the result as a PDF or Word file.</p></article>
    <article class="card step reveal"><span class="num">03</span><h3>Make it yours</h3><p>Pick one prompt from the <a href="prompts.html">library</a>, replace the parts in [square brackets] with your topic, and run it in any AI tool. Then load a <a href="skills.html">skill file</a> and run it again. Compare the answers. No Wi-Fi? Use the <a href="card.html">one-page prompt card</a>.</p></article>
  </div>
</section>

<section>
  <h2 class="title center">Where it helps in a research project</h2>
  <div class="grid">
    <article class="card reveal"><span class="daytag">Early stages</span><h3>Question, ethics, literature</h3><p>Sharpen aims, objectives and a hypothesis, draft a search, and prepare ethics documents with the agent and prompts. Your library's e-resources come first for the full search.</p></article>
    <article class="card reveal"><span class="daytag">Later stages</span><h3>Design, statistics, proposal</h3><p>Prompts help you choose a design and a test, write analysis code and draft each part of a proposal. Your statistician and guide still check every choice.</p></article>
  </div>
</section>

<section class="card rules reveal">
  <h2 class="title">Rules for using AI in research</h2>
  <ol>
    <li><b>Verify.</b> Open every reference in PubMed. Re-check every number and every statistical result.</li>
    <li><b>De-identify.</b> No patient names, hospital numbers, phone numbers, photographs or ID numbers in any AI tool. Use synthetic data to practise.</li>
    <li><b>Disclose.</b> Say which tools you used and for what, as ICMJE and your journal require. AI is never an author.</li>
    <li><b>Stay the author.</b> You must be able to explain and defend every sentence and every choice.</li>
  </ol>
  <p><a class="btn line" href="sample_dialysis_fatigue.csv" download>Synthetic practice dataset (CSV) <span class="arr">&rarr;</span></a> <a class="btn line" href="sample_dialysis_fatigue_codebook.txt" download>Codebook <span class="arr">&rarr;</span></a></p>
  <p class="small">No real patients. The fatigue score runs from 0 to 52, and a higher score means less fatigue. Two errors are planted on purpose for the data-cleaning exercise; the codebook names them.</p>
</section>
"""
    page("index.html", "Start", body + workshop_blocks())


def build_agent():
    prog_opts = "".join(f'<option value="{E(q)}">{E(prog)}: {E(q)}</option>' for prog, q, n in PROGRAMMES)
    body = """
<section class="hero small">
  <h1>Research agent</h1>
  <p class="lead">An agent is AI that works in steps and uses tools. This one plans a question, searches PubMed for real records, summarises only what it found, and then checks its own citations.</p>
</section>
<div id="agent-off" class="card warn-box" hidden>The AI steps are switched off on this site right now. You can still run step 2 on the <a href="pubmed.html">PubMed page</a>, and use the <a href="prompts.html">prompt library</a> in any AI tool.</div>
<section class="card">
  <label for="q"><b>Your research idea</b> (no patient or personal data)</label>
  <textarea id="q" rows="3" maxlength="600" placeholder="e.g. Does a WhatsApp reminder improve follow-up visits after cataract surgery?"></textarea>
  <label for="prog" class="small">Or pick your programme's question from the talk</label>
  <select id="prog"><option value="">Choose a programme…</option>{prog_opts}</select>
  <p class="small"><b>Before FINER, the agent needs three facts.</b> Leave a box empty and it will say "not stated" instead of calling the study feasible.</p>
  <div class="ctxgrid">
    <label>Time available<select id="ctime"><option value="">Not stated</option><option>6 months</option><option>1 year</option><option>18 months</option><option>2 years or more</option></select></label>
    <label>Funding<select id="cfund"><option value="">Not stated</option><option>No funding</option><option>Small institutional grant</option><option>External grant</option></select></label>
    <label>Access<select id="cacc"><option value="">Not stated</option><option>One hospital or institution</option><option>Records only, no new participants</option><option>Several sites or the community</option></select></label>
  </div>
  <div class="row">
    <input id="code" type="text" placeholder="Access code" hidden>
    <button id="run" class="btn solid">Run the agent</button>
  </div>
  <p class="small">Examples: <a href="#" class="ex">Prevalence of hypertension among fishermen in coastal Karnataka</a> · <a href="#" class="ex">Effect of a discharge-process redesign on discharge time in a tertiary hospital</a> · <a href="#" class="ex">Exercise during haemodialysis and fatigue</a></p>
</section>

<ol class="steps">
  <li id="s1"><h3>Step 1 · Plan <span class="state"></span></h3><div class="out"></div></li>
  <li id="s2"><h3>Step 2 · Search PubMed (a tool, no AI) <span class="state"></span></h3><div class="out"></div></li>
  <li id="s3"><h3>Step 3 · Summarise only what was found <span class="state"></span></h3><div class="out"></div></li>
  <li id="s4"><h3>Step 4 · Check its own citations <span class="state"></span></h3><div class="out"></div></li>
</ol>
<div class="row exportbar" id="agent-export" hidden><button class="btn line" data-export="ol.steps" data-mode="print" data-title="Research agent results" data-lead="#q" data-lead-label="Research idea">Print or save as PDF →</button><button class="btn line" data-export="ol.steps" data-mode="word" data-title="Research agent results" data-lead="#q" data-lead-label="Research idea">Save as Word →</button><button class="btn line" id="agent-log">Download search log (CSV) →</button></div>
<p class="small">The AI steps run on a shared free key, so each network address gets about 10 agent runs an hour (phones on the same Wi-Fi share them). Use it for learning, not for your final work. Your own search, reading and appraisal are what go into your thesis.</p>
"""
    body = body.replace("{prog_opts}", prog_opts)
    page("agent.html", "AI agent", body, ("agent.js", "export.js"))


def build_pubmed():
    body = """
<section class="hero small">
  <h1>Live PubMed search</h1>
  <p class="lead">Paste a search string (from the agent, a prompt, or your own) and see the real records with their PMIDs. Free, no AI involved.</p>
</section>
<section class="card">
  <label for="pq"><b>Search string</b></label>
  <textarea id="pq" rows="3" placeholder='e.g. ("Renal Dialysis"[Mesh] OR haemodialysis[tiab] OR hemodialysis[tiab]) AND (exercise[tiab] OR "Exercise Therapy"[Mesh]) AND fatigue[tiab]'></textarea>
  <div class="row"><select id="pn"><option>5</option><option selected>8</option><option>10</option></select><button id="prun" class="btn solid">Search PubMed</button><a id="popen" class="btn" target="_blank" rel="noopener" href="https://pubmed.ncbi.nlm.nih.gov">Open in PubMed</a></div>
</section>
<div id="pout"></div>
<div class="row exportbar" id="pubmed-export" hidden><button class="btn line" data-export="#pout" data-mode="print" data-title="PubMed search results" data-lead="#pq" data-lead-label="Search string">Print or save as PDF →</button><button class="btn line" data-export="#pout" data-mode="word" data-title="PubMed search results" data-lead="#pq" data-lead-label="Search string">Save as Word →</button><button class="btn line" id="pubmed-log">Download search log (CSV) →</button></div>
"""
    page("pubmed.html", "PubMed", body, ("pubmed.js", "export.js"))


def build_prompts():
    toc = " · ".join(f'<a href="#{sid}">{E(t)}</a>' for sid, t, _ in STAGES)
    parts = []
    n = 0
    for sid, title, items in STAGES:
        cards = []
        for p in items:
            n += 1
            text = render_prompt(p)
            tags = f'<span class="tag">{E(p["stream"])}</span>'
            if "india" in p["flags"]:
                tags += '<span class="tag in">India</span>'
            privacy = ('<p class="nopaste"><b>Never paste:</b> names, hospital or IP numbers, phone numbers, addresses, photos or exact dates of birth. Use synthetic or de-identified text only.</p>'
                       if "data" in p["flags"] else "")
            cards.append(f"""<article class="card prompt" id="p{n}" data-text="{E((p['title']+' '+p['stream']+' '+p['flags']+' '+text).lower())}">
  <div class="tool-head"><h3>{E(p['title'])}</h3><span class="tags">{tags}</span></div>
  <pre class="ptext">{E(text)}</pre>
  {privacy}
  <div class="row actions"><button class="btn copy">Copy</button><a class="btn open" data-to="chatgpt">ChatGPT</a><a class="btn open" data-to="claude">Claude</a><a class="btn open" data-to="perplexity">Perplexity</a><button class="btn" data-export="#p{n}" data-mode="print" data-title="Prompt: {E(p['title'])}">PDF</button><button class="btn" data-export="#p{n}" data-mode="word" data-title="Prompt: {E(p['title'])}">Word</button></div>
  <p class="warn"><b>Your check:</b> {E(p['check'])}</p>
</article>""")
        parts.append(f'<section id="{sid}"><h2 class="title">{E(title)}</h2><div class="grid">{"".join(cards)}</div></section>')
    body = f"""
<section class="hero small">
  <h1>Prompt library</h1>
  <p class="lead">{n} prompts for every stage of research. Each one has the same five parts, so you learn one pattern and use it anywhere.</p>
  <input id="filter" type="search" placeholder="Filter prompts, e.g. sample size, MPH, India, consent">
  <p class="small toc">{toc}</p>
  <div class="row exportbar"><button class="btn line" data-export="main section[id]" data-mode="print" data-title="Prompt library" data-lead="#filter" data-lead-label="Filter">Print all prompts →</button><button class="btn line" data-export="main section[id]" data-mode="word" data-title="Prompt library" data-lead="#filter" data-lead-label="Filter">Save all as Word →</button><a class="btn yellow" href="card.html">One-page prompt card →</a></div>
  <p class="small">Saves the prompts shown. Type in the filter first to save only some.</p>
</section>
<section class="card anatomy">
  <h2 class="title">The five parts of a good research prompt</h2>
  <div class="grid five">
    <div><b>ROLE</b><p>Who the AI should act as: tutor, librarian, statistician, ethics member, editor.</p></div>
    <div><b>CONTEXT</b><p>Your facts, in [square brackets]: topic, setting, time, funding, access.</p></div>
    <div><b>TASK</b><p>One clear job, with a verb: draft, compare, check, translate.</p></div>
    <div><b>OUTPUT</b><p>The shape you want back: a table, five bullets, one sentence.</p></div>
    <div><b>RULES</b><p>The limits: use only what I paste, no invented references, say when unsure.</p></div>
  </div>
  <p class="small">Every prompt ends the same way: the AI asks you up to three questions first, and finishes with a list of what you must verify yourself. Prompts marked <span class="tag in">India</span> follow ICMR, CTRI or Indian languages.</p>
</section>
{''.join(parts)}
"""
    page("prompts.html", "Prompts", body, ("export.js",))


def build_platforms():
    body = f"""
<section class="hero small">
  <h1>AI platforms</h1>
  <p class="lead">General assistants, research tools, Google DeepMind's science tools and Indian platforms, each with one research example. Links checked on 18 Dec 2026.</p>
  <input id="filter" type="search" placeholder="Filter, e.g. Kannada, PDF, free">
  <div class="row exportbar"><button class="btn line" data-export="main section[id]" data-mode="print" data-title="AI platforms for research" data-lead="#filter" data-lead-label="Filter">Print the list →</button><button class="btn line" data-export="main section[id]" data-mode="word" data-title="AI platforms for research" data-lead="#filter" data-lead-label="Filter">Save list as Word →</button></div>
  <p class="small toc"><a href="#general">International assistants</a> · <a href="#research">Research tools</a> · <a href="#deepmind">Google DeepMind</a> · <a href="#indian">Indian platforms</a></p>
</section>
<section id="general"><h2 class="title">International general assistants</h2>{tool_cards(GENERAL)}</section>
<section id="research"><h2 class="title">Research-specific tools</h2>{tool_cards(RESEARCH)}</section>
<section id="deepmind"><h2 class="title">Google DeepMind: open models and science tools</h2><p class="card">{E(NOTE_DEEPMIND)}</p>{tool_cards(DEEPMIND)}</section>
<section id="indian"><h2 class="title">Indian platforms</h2><p class="card warn-box">{E(NOTE_INDIAN)}</p>{tool_cards(INDIAN)}</section>
"""
    page("platforms.html", "Platforms", body, ("export.js",))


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
  <div class="cta"><a class="btn solid" href="skills/all-research-skills.zip" download>Download all {len(names)} skills</a></div>
</section>
<section class="card">
  <h2 class="title">How to use them</h2>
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


def build_connect():
    def cards(items):
        out = []
        for name, maker, url, cost, what, try_it, note in items:
            out.append(f"""<article class="card tool" data-text="{E((name+' '+maker+' '+what).lower())}">
  <div class="tool-head"><h3><a href="{E(url)}" target="_blank" rel="noopener">{E(name)}</a></h3><span class="tag">{E(cost)}</span></div>
  <p class="maker">{E(maker)}</p>
  <p>{E(what)}</p>
  <p><b>Try:</b> {E(try_it)}</p>
  <p class="warn"><b>Note:</b> {E(note)}</p>
</article>""")
        return '<div class="grid">' + "".join(out) + "</div>"

    rag = []
    for name, maker, url, cost, what, try_it in CX.RAG:
        rag.append(f"""<article class="card tool" data-text="{E((name+' '+maker+' '+what).lower())}">
  <div class="tool-head"><h3><a href="{E(url)}" target="_blank" rel="noopener">{E(name)}</a></h3><span class="tag">{E(cost)}</span></div>
  <p class="maker">{E(maker)}</p>
  <p>{E(what)}</p>
  <p><b>Try:</b> {E(try_it)}</p>
</article>""")
    skills = []
    for name, maker, url, what, note in CX.SKILLS:
        ext = "" if url.endswith(".html") else ' target="_blank" rel="noopener"'
        skills.append(f"""<article class="card tool">
  <div class="tool-head"><h3><a href="{E(url)}"{ext}>{E(name)}</a></h3></div>
  <p class="maker">{E(maker)}</p>
  <p>{E(what)}</p>
  <p class="warn"><b>Note:</b> {E(note)}</p>
</article>""")
    how = "".join(f"<li><b>{E(a)}:</b> {E(b)}</li>" for a, b in CX.MCP_HOW)
    safety = "".join(f"<li>{E(x)}</li>" for x in CX.SAFETY)
    body = f"""
<section class="hero small">
  <h1>Connect your AI to research tools</h1>
  <p class="lead">Three ways to move an AI from answering from memory to working from real sources: connectors (MCP), chat with your own papers (RAG), and skill files. Links checked on 18 Dec 2026.</p>
  <input id="filter" type="search" placeholder="Filter, e.g. PubMed, Zotero, free, offline">
  <p class="small toc"><a href="#mcp">Connectors (MCP)</a> · <a href="#rag">Chat with your papers (RAG)</a> · <a href="#skillfiles">Skill files</a> · <a href="#safe">Use them safely</a></p>
  <div class="row exportbar"><button class="btn line" data-export="main section[id]" data-mode="print" data-title="Connect your AI to research tools" data-lead="#filter" data-lead-label="Filter">Print this page →</button><button class="btn line" data-export="main section[id]" data-mode="word" data-title="Connect your AI to research tools" data-lead="#filter" data-lead-label="Filter">Save as Word →</button></div>
</section>
<section id="mcp">
  <h2 class="title">1. Connectors (MCP)</h2>
  <p class="card">{E(CX.MCP_INTRO)}</p>
  <h3 class="sub">Official connectors in the Claude directory</h3>
  {cards(CX.MCP_OFFICIAL)}
  <h3 class="sub">Community connector, for confident users</h3>
  {cards(CX.MCP_COMMUNITY)}
  <div class="card"><h3>How to add one</h3><ul>{how}</ul></div>
</section>
<section id="rag">
  <h2 class="title">2. Chat with your own papers (RAG)</h2>
  <p class="card">{E(CX.RAG_INTRO)}</p>
  <div class="grid">{''.join(rag)}</div>
</section>
<section id="skillfiles">
  <h2 class="title">3. Published skill files</h2>
  <p class="card">{E(CX.SKILLS_INTRO)}</p>
  <div class="grid">{''.join(skills)}</div>
</section>
<section id="safe">
  <h2 class="title">Use them safely</h2>
  <div class="card warn-box"><ul>{safety}</ul></div>
</section>
"""
    page("connect.html", "Connect", body, ("export.js",))


def build_card():
    habits = "".join(f"<li><b>{E(h)}.</b> {E(t)}</li>" for h, t in CARD.HABITS)
    prompts = "".join(f'<div class="cp"><b>{E(st)}</b><p>{E(t)}</p></div>' for st, t in CARD.PROMPTS)
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(CARD.TITLE)}</title><link rel="stylesheet" href="css/card.css"></head><body>
<div class="bar"><a href="index.html">&larr; Back to the site</a><button onclick="window.print()">Print or save as PDF</button><a href="prompt_card.pdf" download>Download PDF</a></div>
<main class="sheet">
<header><div><h1>{E(CARD.TITLE)}</h1><p>Works in any AI tool, even when the site is down. Site: <b>{E(CARD.URL)}</b></p></div><img src="img/qr.png" alt="QR code to {E(CARD.URL)}"></header>
<ul class="habits">{habits}</ul>
<div class="prompts">{prompts}</div>
<p class="checks"><b>Check yourself:</b> {E(CARD.CHECKS)}</p>
<p class="foot">{E(CARD.FOOT)}</p>
</main></body></html>"""
    open(os.path.join(PUB, "card.html"), "w", encoding="utf-8").write(doc)


def main():
    os.makedirs(PUB, exist_ok=True)
    write_downloads()
    build_index()
    build_card()
    build_agent()
    build_pubmed()
    build_prompts()
    build_platforms()
    build_addons()
    build_skills()
    build_connect()
    print("built", sorted(os.listdir(PUB)))


if __name__ == "__main__":
    main()
