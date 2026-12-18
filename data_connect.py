# "Connect your AI" page: MCP connectors, chat-with-your-papers (RAG) tools and published skill files.
# Every link below was opened on 18 December 2026. Fields: name, maker, url, cost, what, try_it, note

MCP_INTRO = ("MCP (Model Context Protocol) is an open standard that lets an AI app connect to outside tools and data. "
             "The official site compares it to a USB-C port for AI. A connector built on MCP lets the AI search a "
             "database itself and show you the records, instead of answering from memory.")

MCP_OFFICIAL = [
    ("PubMed connector", "Anthropic (verified)", "https://claude.com/connectors/pubmed", "Free for all Claude users, no sign-in",
     "Searches PubMed, reads abstracts and metadata, gets PubMed Central full text where it exists, and finds related articles.",
     "Turn it on, then ask: \"Search PubMed for randomised trials of intradialytic exercise and fatigue since 2015. List PMID, design and sample size.\"",
     "Open every PMID yourself before you cite it."),
    ("Clinical Trials connector", "Anthropic (verified)", "https://claude.com/connectors/clinical-trials", "No sign-in",
     "Searches ClinicalTrials.gov (the US NIH registry): trial details, eligibility, endpoints, sponsors.",
     "\"Find completed trials of video laryngoscopy versus direct laryngoscopy and list their primary outcomes.\"",
     "Indian trials are registered on CTRI, which this connector does not cover. Search ctri.nic.in yourself."),
    ("bioRxiv and medRxiv connector", "Anthropic (verified)", "https://claude.com/connectors/biorxiv", "No sign-in",
     "Searches preprints in biology and medicine posted before peer review.",
     "\"Find medRxiv preprints from 2026 on AI-read ECG for left ventricular dysfunction.\"",
     "Preprints are not peer reviewed. Say so whenever you cite one."),
    ("Consensus connector", "Consensus (verified listing)", "https://claude.com/connectors/consensus", "Needs a Consensus sign-in; free and paid plans",
     "Answers a research question from over 400 million papers drawn from Semantic Scholar, OpenAlex and PubMed, with filters for year and study design.",
     "\"Does high-flow nasal oxygen after extubation reduce reintubation compared with non-invasive ventilation? Show only RCTs and meta-analyses.\"",
     "This is also the easiest way to reach Semantic Scholar's papers inside Claude; there is no official Semantic Scholar connector."),
    ("Scholar Gateway connector", "John Wiley & Sons (verified)", "https://claude.com/connectors/scholar-gateway", "Needs a sign-in; check Wiley's terms",
     "Searches full text of Wiley journals and returns citations with DOI links.",
     "\"What do Wiley nursing journals report on turnover intention among Indian nurses?\"",
     "Covers one publisher only, so it is never a complete search."),
]

MCP_COMMUNITY = [
    ("Zotero MCP", "Community project (MIT licence)", "https://github.com/54yyyu/zotero-mcp", "Free; needs Zotero and some setup on your computer",
     "Lets Claude Desktop, ChatGPT and other MCP apps search your own Zotero library, read your PDFs and annotations, and search by meaning.",
     "\"From my Zotero collection 'Dialysis fatigue', list the papers that used FACIT-Fatigue and their sample sizes.\"",
     "Community code, not an official Zotero product. Install only if you are comfortable with a terminal, and keep patient files out of the library."),
]

MCP_HOW = [
    ("Claude (web, desktop or phone)", "Settings, then Connectors, then Browse connectors. Pick PubMed and press Connect. Then turn it on for a chat from the tools menu under the message box."),
    ("Claude Desktop with a local server", "For community servers such as Zotero MCP: follow the project's own install guide, then restart Claude Desktop."),
    ("ChatGPT and others", "Several other AI apps now accept MCP connectors too. Look for Connectors or MCP in that app's settings; names and plans change often."),
]

RAG_INTRO = ("RAG (retrieval-augmented generation) means the AI first retrieves passages from documents you give it and "
             "then answers from those passages, with a pointer to where each answer came from. For students this is "
             "\"chat with your own papers\". It cuts invented facts, but it can still misread a passage, so you open "
             "the cited page every time.")

RAG = [
    ("Gemini Notebook (formerly NotebookLM)", "Google", "https://notebooklm.google.com", "Free tier: 100 notebooks, 50 sources each",
     "Upload PDFs, links or notes and ask questions. Every answer has numbered citations that open the exact passage.",
     "Upload 10 open-access papers on your topic and ask: \"Which of these used a validated fatigue scale, and which scale?\""),
    ("Claude Projects or ChatGPT Projects", "Anthropic / OpenAI", "https://claude.ai", "Free with limits; more on paid plans",
     "Add your papers and a skill file to a Project, and every chat in it reads them first.",
     "Add your 5 key papers and the evidence-table skill, then ask for an evidence table with PMIDs."),
    ("Elicit", "Elicit", "https://elicit.com", "Free and paid",
     "Finds papers and extracts set columns (population, design, outcome) into a table you can export.",
     "Ask your question, then add columns for sample size and outcome measure."),
    ("SciSpace", "SciSpace", "https://scispace.com", "Free and paid",
     "Chat with a single PDF, explain a confusing paragraph or table, and run a literature search.",
     "Open a statistics-heavy paper and ask it to explain the main table line by line."),
    ("Zotero with Zotero MCP", "Zotero plus a community connector", "https://www.zotero.org", "Free",
     "Your own reference library becomes searchable by meaning from an AI app (see the MCP section above).",
     "Best for faculty who already keep everything in Zotero."),
    ("AnythingLLM Desktop", "Mintplex Labs (open source, MIT)", "https://anythingllm.com", "Free desktop app for Windows, Mac and Linux",
     "Runs on your own computer, with a built-in local model, so documents can stay on your machine.",
     "A safer place to experiment with unpublished drafts. Check its settings: a cloud model sends text out."),
]

SKILLS_INTRO = ("A skill is a folder with a SKILL.md file: written instructions, and sometimes scripts, that the AI loads "
                "when a task needs them. Skills follow an open standard, so the same file works in Claude, and as "
                "plain instructions in ChatGPT or Gemini.")

SKILLS = [
    ("Anthropic's public skills repository", "Anthropic", "https://github.com/anthropics/skills",
     "Example skills, the Agent Skills specification and a template, including the Word, PDF, PowerPoint and Excel skills that Claude uses. A good model of how to write your own.",
     "Apache 2.0 for most skills; the README says they are for demonstration and learning, so test before relying on them."),
    ("Agent Skills standard", "Open standard", "https://agentskills.io",
     "The format that SKILL.md files follow, so one skill works across AI apps.",
     "Read this before you write a department skill."),
    ("Scientific Agent Skills (formerly Claude Scientific Skills)", "K-Dense AI (MIT licence)", "https://github.com/k-dense-ai/scientific-agent-skills",
     "A large community collection: literature review, paper lookup, scientific writing, peer review, statistical analysis, power and experimental design, plus many lab and database skills.",
     "Built mainly for coding agents such as Claude Code. Read a skill before you install it, and borrow only what suits a postgraduate."),
    ("Your eight research skills on this site", "This workshop", "skills.html",
     "Research question builder, PubMed search strategist, evidence table and appraisal, study design and sample size, research ethics checker, statistics test chooser, IMRaD manuscript writer, journal selection.",
     "Written for Indian postgraduates and checked against ICMR, CTRI and EQUATOR. Download them free."),
]

SAFETY = [
    "Add only connectors from the official directory or from a maker you can name.",
    "A connector can read what you give it access to. Never connect a folder or library that holds patient data.",
    "Read a skill file before you install it: it is instructions that the AI will follow.",
    "Connectors and skills do not make an answer true. Open the record, the PDF page or the PMID yourself.",
    "Write down the tool, the date and what it did in your prompt log, for your Methods and your AI disclosure.",
]
