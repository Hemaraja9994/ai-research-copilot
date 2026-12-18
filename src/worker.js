// Research Co-Pilot Lab: Cloudflare Worker
// Serves the static site from /public and runs three small API routes:
//   POST /api/plan       AI step: question -> framework, PICO parts, PubMed search string
//   GET  /api/pubmed     No AI: runs the search on PubMed and returns titles and abstracts
//   POST /api/summarise  AI step: builds an evidence table from the abstracts it was given
//   GET  /api/status     Says whether the AI agent is switched on (no secrets shown)
//
// Settings (Cloudflare dashboard > Worker > Settings > Variables and Secrets):
//   AI_PROVIDER      "gemini" (default) or "anthropic"
//   GEMINI_API_KEY   secret, if AI_PROVIDER is gemini
//   GEMINI_MODEL     optional, default below
//   ANTHROPIC_API_KEY secret, if AI_PROVIDER is anthropic
//   ANTHROPIC_MODEL  optional, default below
//   WORKSHOP_CODE    optional secret; when set, the agent asks for this code
//   NCBI_API_KEY     optional secret; raises PubMed's limit from 3 to 10 requests a second
//   NCBI_EMAIL       optional; NCBI asks tools to send a contact email

const DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite";
const DEFAULT_ANTHROPIC_MODEL = "claude-haiku-5-5";
const MAX_QUESTION = 600;
const MAX_RECORDS = 10;

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (!url.pathname.startsWith("/api/")) {
      const asset = await env.ASSETS.fetch(request);
      const headers = new Headers(asset.headers);
      headers.set("x-content-type-options", "nosniff");
      headers.set("referrer-policy", "strict-origin-when-cross-origin");
      headers.set("x-frame-options", "SAMEORIGIN");
      return new Response(asset.body, { status: asset.status, statusText: asset.statusText, headers });
    }
    try {
      if (url.pathname === "/api/status") return json(status(env));
      if (url.pathname === "/api/pubmed" && request.method === "GET") {
        return json(await pubmed(url.searchParams.get("q") || "", url.searchParams.get("n"), env));
      }
      if (request.method !== "POST") return json({ error: "Use POST for this route." }, 405);
      const body = await request.json().catch(() => ({}));
      const gate = checkGate(body, env);
      if (gate) return json({ error: gate }, 403);
      if (url.pathname === "/api/plan") {
        const limited = await overLimit(request, env);
        if (limited) return json({ error: limited }, 429);
      }
      if (url.pathname === "/api/plan") return json(await plan(body, env));
      if (url.pathname === "/api/summarise") return json(await summarise(body, env));
      return json({ error: "Unknown route." }, 404);
    } catch (err) {
      return json({ error: String(err && err.message ? err.message : err) }, 500);
    }
  },
};

// Usage limit: about RUNS_PER_HOUR agent runs per person (by network address) per hour,
// plus a short burst guard through Cloudflare's rate-limit binding when it is set up.
const RUNS_PER_HOUR = 10; // default; set a RUNS_PER_HOUR variable in Cloudflare to change it without code
const runLog = new Map(); // address -> list of run times (kept in this Worker copy's memory)

async function overLimit(request, env) {
  const who = request.headers.get("cf-connecting-ip") || "unknown";
  const msg = "You have used the agent many times in a short while. Please try again in a little while; the PubMed search and the prompts still work.";
  if (env.AGENT_LIMIT && typeof env.AGENT_LIMIT.limit === "function") {
    try {
      const { success } = await env.AGENT_LIMIT.limit({ key: who });
      if (!success) return msg;
    } catch {}
  }
  const cap = Math.max(1, parseInt(env.RUNS_PER_HOUR, 10) || RUNS_PER_HOUR);
  const now = Date.now();
  const recent = (runLog.get(who) || []).filter((t) => now - t < 3600e3);
  if (recent.length >= cap) return `This network has used its ${cap} agent runs for this hour. Try again later, or switch to mobile data; the PubMed search and the prompts still work.`;
  recent.push(now);
  runLog.set(who, recent);
  if (runLog.size > 5000) runLog.clear();
  return null;
}

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
      "x-content-type-options": "nosniff",
      "referrer-policy": "strict-origin-when-cross-origin",
    },
  });
}

function status(env) {
  const provider = (env.AI_PROVIDER || "gemini").toLowerCase();
  const hasKey = provider === "anthropic" ? !!env.ANTHROPIC_API_KEY : !!env.GEMINI_API_KEY;
  return {
    agent: hasKey ? "on" : "off",
    provider,
    model: provider === "anthropic" ? env.ANTHROPIC_MODEL || DEFAULT_ANTHROPIC_MODEL : env.GEMINI_MODEL || DEFAULT_GEMINI_MODEL,
    needsCode: !!env.WORKSHOP_CODE,
  };
}

function checkGate(body, env) {
  if (env.WORKSHOP_CODE && String(body.code || "").trim() !== String(env.WORKSHOP_CODE).trim()) {
    return "Please enter the access code.";
  }
  const q = String(body.question || "");
  if (q.length > MAX_QUESTION) return `Please keep the question under ${MAX_QUESTION} characters.`;
  if (looksPersonal(q)) {
    return "This looks like it contains a phone number, ID number or email. Never enter patient or personal data here.";
  }
  return null;
}

// Emails, Aadhaar written as 4-4-4, and runs of 10 digits or more (a mobile or a longer ID).
// A PMID is 7 or 8 digits, so it is not an ID. A labelled PMID is removed before the digit check.
function looksPersonal(q) {
  if (/[\w.+-]+@[\w-]+\.[\w.]+/.test(q)) return true;
  if (/\b\d{4}\s+\d{4}\s+\d{4}\b/.test(q)) return true;
  const stripped = String(q).replace(/\bpmid\s*:?\s*\d{7,8}\b/gi, " ");
  return /\d{10,}/.test(stripped.replace(/\s/g, ""));
}

// ---------- AI calls ----------

async function callModel(env, system, user, maxTokens = 1500) {
  const provider = (env.AI_PROVIDER || "gemini").toLowerCase();
  if (provider === "anthropic") {
    if (!env.ANTHROPIC_API_KEY) throw new Error("The AI agent is switched off: no Anthropic key is set.");
    const r = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST",
      headers: {
        "x-api-key": env.ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
      },
      body: JSON.stringify({
        model: env.ANTHROPIC_MODEL || DEFAULT_ANTHROPIC_MODEL,
        max_tokens: maxTokens,
        system,
        messages: [{ role: "user", content: user }],
      }),
    });
    const data = await r.json();
    if (!r.ok) throw new Error("AI service error: " + (data.error && data.error.message ? data.error.message : r.status));
    return (data.content || []).map((c) => c.text || "").join("");
  }
  if (!env.GEMINI_API_KEY) throw new Error("The AI agent is switched off: no Gemini key is set.");
  const model = env.GEMINI_MODEL || DEFAULT_GEMINI_MODEL;
  const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(model)}:generateContent`, {
    method: "POST",
    headers: { "x-goog-api-key": env.GEMINI_API_KEY, "content-type": "application/json" },
    body: JSON.stringify({
      systemInstruction: { parts: [{ text: system }] },
      contents: [{ role: "user", parts: [{ text: user }] }],
      generationConfig: { temperature: 0.2, maxOutputTokens: maxTokens, responseMimeType: "application/json" },
    }),
  });
  const data = await r.json();
  if (!r.ok) {
    const msg = data.error && data.error.message ? data.error.message : String(r.status);
    if (r.status === 429) throw new Error("The AI service is busy (too many people at once). Wait 30 seconds and try again.");
    throw new Error("AI service error: " + msg);
  }
  const parts = (((data.candidates || [])[0] || {}).content || {}).parts || [];
  return parts.map((p) => p.text || "").join("");
}

function parseJSON(text) {
  const t = String(text).trim().replace(/^```(?:json)?\s*/i, "").replace(/```\s*$/, "");
  try {
    return JSON.parse(t);
  } catch {
    const m = t.match(/\{[\s\S]*\}/);
    if (m) return JSON.parse(m[0]);
    throw new Error("The AI reply was not in the expected format. Please try again.");
  }
}

// Step 1: plan
async function plan(body, env) {
  const question = String(body.question || "").trim();
  if (question.length < 10) throw new Error("Please type a research idea of at least a few words.");
  const pick = (v) => String(v || "").replace(/[\r\n]+/g, " ").trim().slice(0, 120) || "not stated";
  const ctx = { time: pick(body.time), funding: pick(body.funding), access: pick(body.access) };
  const system = [
    "You are a research methods tutor for first-year postgraduates in allied health, public health and hospital administration in India. They work under a Scientific Review Board and an Ethics Committee. You help them think. You do not do the research for them.",
    "Pick one framework and say why in the framework field: PICO only when an intervention can be assigned; PECO for an exposure in an observational study; PIRD for diagnostic accuracy; PEO or SPIDER for experiences and qualitative work; PCC only for a scoping review.",
    "A prevalence survey, audit, waiting-time study or quality-improvement project is a primary study. Never label it PCC.",
    "Judge feasibility first, against the student's stated time, funding and access to participants or records, before the rest of FINER. Where any of these is not stated, say so in Feasible and do not call the study feasible.",
    "Recommend one design and one alternative, and name the main bias of each. For a one-year project with no funding stated, do not recommend a randomised trial. Prefer a design the student can actually finish, and say what would have to be true to choose the stronger design.",
    "PubMed string: two to four concepts. MeSH as Term[Mesh], free text as term[tiab], with British and American spellings. OR inside a concept, AND between concepts. Leave the comparator out unless it is essential. No date or language limits. Do not use a single broad word such as delay[tiab] when a specific phrase exists. Do not use Hospitals, District[Mesh] for a tertiary hospital.",
    "FINER: one short line each. For Novel write only: Not assessed. The student must check PubMed and Shodhganga. Never say a question is novel, new, or locally valuable.",
    "Never invent studies, authors, PMIDs, prevalence figures or sample sizes. Reply with JSON only.",
  ].join(" ");
  const user = `Student's idea: """${question}"""
Time available: ${ctx.time}
Funding: ${ctx.funding}
Access to participants or records: ${ctx.access}

Return JSON with exactly these keys:
{
 "framework": "PICO|PECO|PIRD|PEO|SPIDER|PCC",
 "elements": [{"label": "P", "meaning": "Population", "value": "..."}],
 "refined_question": "one clear sentence",
 "study_design": "recommended design, one alternative, and the main bias of each, in two sentences",
 "pubmed_query": "the search string",
 "finer": {"Feasible": "...", "Interesting": "...", "Novel": "Not assessed. The student must check PubMed and Shodhganga.", "Ethical": "...", "Relevant": "..."},
 "caution": "Run this search yourself. Read the hit count. Open the first 20 records. If the count is 0 or over 5000, one concept is too narrow or too wide."
}`;
  const out = parseJSON(await callModel(env, system, user, 1200));
  out.pubmed_query = String(out.pubmed_query || "").slice(0, 1500);
  out.context = ctx;
  return out;
}

// Step 3: summarise only from retrieved records
async function summarise(body, env) {
  const question = String(body.question || "").trim();
  const records = Array.isArray(body.records) ? body.records.slice(0, MAX_RECORDS) : [];
  if (!records.length) throw new Error("There are no PubMed records to summarise. Run the search first.");
  const allowed = new Set(records.map((r) => String(r.pmid)));
  const corpus = records
    .map((r) => `PMID ${r.pmid} | ${r.year} | ${r.journal}\nTitle: ${r.title}\nAbstract: ${String(r.abstract || "No abstract available").slice(0, 2500)}`)
    .join("\n\n---\n\n");
  const system = [
    "You are a careful evidence assistant. Use ONLY the PubMed records provided. Never add studies, numbers or PMIDs that are not in the records.",
    "If an abstract does not report something, write 'not reported'. Copy numbers exactly. Do not round them or turn a cross-sectional study into a trial.",
    "Do not say the literature has a gap beyond these records. A gap here is only a gap in what was retrieved. Keep each cell short. Reply with JSON only.",
  ].join(" ");
  const user = `Research question: """${question}"""

Records:
${corpus}

Return JSON:
{
 "table": [{"pmid": "...", "design": "...", "population": "...", "finding": "...", "relevant": "yes|partly|no"}],
 "summary": "4 to 6 sentences on what these records suggest, citing PMIDs in brackets like [PMID 12345678]",
 "gaps": ["two or three gaps a student could study"],
 "next_steps": ["three things the student must do before trusting this, e.g. read full texts, appraise with the right checklist"]
}`;
  const out = parseJSON(await callModel(env, system, user, 2000));
  // Step 4 is code, not the model. Ignore any citation_check the model may have written.
  delete out.citation_check;
  const digits = (v) => String(v || "").replace(/\D/g, "");
  const cited = new Set();
  const rawTable = Array.isArray(out.table) ? out.table : [];
  for (const row of rawTable) if (digits(row && row.pmid)) cited.add(digits(row.pmid));
  for (const m of JSON.stringify({ summary: out.summary, gaps: out.gaps, next_steps: out.next_steps }).matchAll(/\b(\d{7,9})\b/g)) cited.add(m[1]);
  const unknown = [...cited].filter((p) => !allowed.has(p));
  // Keep only rows whose PMID came from this search, and mark any other number in the text.
  out.table = rawTable.filter((r) => allowed.has(digits(r && r.pmid)));
  const removed = rawTable.length - out.table.length;
  const mark = (t) => String(t || "").replace(/\b(\d{7,9})\b/g, (m) => (allowed.has(m) ? m : m + " (not in this search, ignore)"));
  out.summary = mark(out.summary);
  if (Array.isArray(out.gaps)) out.gaps = out.gaps.map(mark);
  if (Array.isArray(out.next_steps)) out.next_steps = out.next_steps.map(mark);
  out.citation_check = {
    by: "code",
    retrieved: allowed.size,
    cited: [...cited].filter((p) => allowed.has(p)).length,
    not_in_search: unknown,
    rows_removed: removed,
    verdict: unknown.length || removed
      ? "Warning: the AI cited numbers that were not in this search. Those rows were removed and those numbers are marked. Treat the whole summary with extra care."
      : "Every PMID cited came from this search.",
  };
  return out;
}

// ---------- PubMed (NCBI E-utilities) ----------

async function pubmed(q, n, env) {
  q = String(q).trim().slice(0, 1500);
  if (!q) throw new Error("Type a search first.");
  const count = Math.min(Math.max(parseInt(n || "8", 10) || 8, 1), MAX_RECORDS);
  const common = new URLSearchParams({ tool: "research-copilot-lab" });
  if (env.NCBI_EMAIL) common.set("email", env.NCBI_EMAIL);
  if (env.NCBI_API_KEY) common.set("api_key", env.NCBI_API_KEY);
  const base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/";

  const sp = new URLSearchParams(common);
  sp.set("db", "pubmed");
  sp.set("term", q);
  sp.set("retmode", "json");
  sp.set("retmax", String(count));
  sp.set("sort", "relevance");
  const sr = await ncbi(base + "esearch.fcgi?" + sp.toString());
  if (!sr.ok) throw new Error(sr.status === 429 ? "PubMed is busy. Wait a few seconds and try again." : "PubMed search failed (" + sr.status + ").");
  const sj = await sr.json();
  const ids = (sj.esearchresult && sj.esearchresult.idlist) || [];
  const total = parseInt((sj.esearchresult && sj.esearchresult.count) || "0", 10);
  if (!ids.length) return { total, records: [], query: q };

  const fp = new URLSearchParams(common);
  fp.set("db", "pubmed");
  fp.set("id", ids.join(","));
  fp.set("retmode", "xml");
  await sleep(400);
  const fr = await ncbi(base + "efetch.fcgi?" + fp.toString());
  if (!fr.ok) throw new Error(fr.status === 429 ? "PubMed is busy right now. Wait 20 seconds and press Run again." : "Could not fetch the abstracts (" + fr.status + ").");
  const xml = await fr.text();
  const records = xml
    .split(/<PubmedArticle>/)
    .slice(1)
    .map(parseArticle)
    .filter((r) => r.pmid);
  // keep PubMed's relevance order
  records.sort((a, b) => ids.indexOf(a.pmid) - ids.indexOf(b.pmid));
  return { total, records, query: q };
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// NCBI allows about 3 requests a second per address without a key, and the
// address is shared, so a busy reply (429) is retried with growing waits.
async function ncbi(url) {
  const waits = [800, 1600, 3200, 5000];
  let r;
  for (let i = 0; i <= waits.length; i++) {
    r = await fetch(url, { headers: { "User-Agent": "research-copilot-lab/1.0" } });
    if (r.status !== 429 && r.status !== 503) return r;
    if (i < waits.length) await sleep(waits[i] + Math.floor(Math.random() * 400));
  }
  return r;
}

function tag(s, name) {
  const m = s.match(new RegExp(`<${name}[^>]*>([\\s\\S]*?)</${name}>`));
  return m ? clean(m[1]) : "";
}

function clean(s) {
  return s
    .replace(/<[^>]+>/g, "")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"')
    .replace(/&apos;/g, "'")
    .replace(/&#x([0-9a-f]+);/gi, (_, h) => String.fromCodePoint(parseInt(h, 16)))
    .replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(parseInt(d, 10)))
    .replace(/&amp;/g, "&")
    .replace(/\s+/g, " ")
    .trim();
}

function parseArticle(s) {
  const pmid = tag(s, "PMID");
  const title = tag(s, "ArticleTitle");
  const journal = tag(s, "Title") || tag(s, "ISOAbbreviation");
  const pubDate = (s.match(/<PubDate>([\s\S]*?)<\/PubDate>/) || [])[1] || "";
  const year = tag(pubDate, "Year") || (tag(pubDate, "MedlineDate").match(/\d{4}/) || [""])[0];
  const parts = [...s.matchAll(/<AbstractText([^>]*)>([\s\S]*?)<\/AbstractText>/g)].map((m) => {
    const label = (m[1].match(/Label="([^"]+)"/) || [])[1];
    return (label ? label + ": " : "") + clean(m[2]);
  });
  const types = [...s.matchAll(/<PublicationType[^>]*>([\s\S]*?)<\/PublicationType>/g)].map((m) => clean(m[1]));
  const own = s.replace(/<ReferenceList>[\s\S]*?<\/ReferenceList>/g, "");
  const doi = clean((own.match(/<ELocationID EIdType="doi"[^>]*>([\s\S]*?)<\/ELocationID>/) || own.match(/<ArticleId IdType="doi">([\s\S]*?)<\/ArticleId>/) || [])[1] || "");
  return { pmid, title, journal, year, doi, types: types.slice(0, 3), abstract: parts.join(" ") };
}
