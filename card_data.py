# One-page prompt card: the printed backup for weak Wi-Fi. Same text for card.html and prompt_card.pdf.
URL = "idea-to-impact.pages.dev"
TITLE = "AI as your research co-pilot: prompt card"
HABITS = [
    ("Verify", "Open every reference in PubMed. Re-check every number."),
    ("De-identify", "No names, hospital numbers, phones or photos in any AI tool."),
    ("Disclose", "Say which tool you used, and for what. AI is never an author."),
]
PROMPTS = [
    ("1 Question", "Turn this idea into a PICO or PECO question and judge it against FINER. My time: [1 year]. Funding: [none]. Access: [one hospital]. Do not call it novel. Idea: [paste]"),
    ("2 Search", "Build a PubMed search for: [question]. For each concept list MeSH terms [Mesh] and free-text synonyms [tiab]. OR within a concept, AND between concepts. No date limits."),
    ("3 Read", "Answer only from this abstract: question, participants and number, design, main result with numbers, one limitation. Write 'not reported' if missing. [paste]"),
    ("4 Design", "My objective is [objective]. Offer two suitable designs for a one-year unfunded project, with the main bias of each, and say which you recommend and why."),
    ("5 Ethics", "List everything I must remove before pasting data into an AI tool, with a safe replacement for each. Then check my protocol summary against ICMR 2017 and ICMR AI 2023: [paste, no identifiers]."),
    ("6 Analyse", "Before any analysis, check this file for impossible values, missing data and duplicates. List each problem with the row ID. Do not change anything yet."),
    ("7 Write", "Turn this approved protocol text into a past-tense Methods section following [STROBE]. Do not add anything that is not in the text: [paste]."),
    ("8 Publish", "For each journal I list [names], tell me what to check on its own site, on Think. Check. Submit. and in the indexes it claims. Do not tell me it is indexed."),
]
CHECKS = "PubMed · EQUATOR Network · Think. Check. Submit. · Shodhganga · CTRI · DOAJ · NLM Catalog"
FOOT = "Replace everything in [square brackets]. Run the output past your guide. Keep a search log and a prompt log."
