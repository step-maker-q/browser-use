---
name: avoid-ai-writing
description: >
  Write and edit documentation, READMEs, docstrings, pull request descriptions,
  commit messages, reports, and academic or encyclopedic prose without LLM
  writing tells, grounded in Wikipedia's Signs of AI writing guide and enforced
  by the repository's AISigns Vale style. Use this skill whenever drafting or
  revising prose in this repository, reviewing text that "sounds AI-generated",
  cleaning up chatbot drafts, auditing citations and links, or running Vale
  prose checks. Pair with sciwrite-prose when editing scientific manuscripts.
allowed-tools: Read, Bash
---

# Writing and editing without AI tells

This skill encodes empirical patterns documented in
[Wikipedia:Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)
(including its `Style` and `Markup` guides) alongside the repository's custom
Vale rule suite in `styles/AISigns/`.

## Core rule: fix the substance, not just the surface words

AI tells are symptoms of ungrounded, formulaic generation. Do **not** treat this
guide as a find-and-replace word swap that leaves vague claims, padded sentences,
or unverified citations in place:

1. **Start from verified facts, code, or sources.** Name the exact class, flag,
   metric, date, or citation instead of gesturing at significance.
2. **Say what something is and what it does.** Use plain `is`, `are`, and `has`
   and everyday verbs (`uses`, `writes`, `moves`, `tries`, `fails`) instead of
   stiff synonyms (`utilizes`, `authors`, `relocates`, `attempts`).
3. **Cut commentary that adds no information.** If a trailing clause only says
   why a fact is `important`, `pivotal`, or `a testament to` something, delete
   the clause and keep the fact.
4. **Never invent or guess a URL, DOI, ISBN, arXiv ID, or quote.** Verify every
   reference against an actual file or fetched source.

---

## Running the `AISigns` linter and rhythm audit in this repo

`.vale.ini` enables `AISigns` (from `styles/AISigns/`) alongside `Vale`,
`write-good`, `proselint`, `Readability`, and `alex`, while
`scripts/rhythm_audit.py` measures the statistical and layout patterns that
classifiers like ZeroGPT, GPTZero, and Pangram score:

```bash
./bin/vale path/to/file.md
python3 skills/avoid-ai-writing/scripts/rhythm_audit.py path/to/file.md
```

Use `--strict` on `rhythm_audit.py` (or `--json` for structured output) when
gating a prose draft. Read `references/sources-and-detectors.md` for the
empirical papers behind each threshold and how to combine this skill with
`voice-builder`, `sciwrite-prose`, `humanizer`, `stop-slop`, `unslop`, and
`sepia`. When drafting or revising academic abstracts, literature reviews,
scoping surveys, or empirical research prose, load
`references/empirical-review-voice.md` (also mirrored for `unslop` at
`skills/unslop/references/style-profile.md`) and follow its 6-move IMRaD
cadence, zero-em-dash / no-serial-comma punctuation, zero `-ing` tails, and
exact numeric reporting unless the user specifies another voice.

Severity levels in `styles/AISigns/`:

- **`error` (`AISigns.Placeholders`)** — unambiguous generation or paste bugs
  (placeholders, chatbot citation tokens, AI `utm_source=` tracking parameters,
  prompt-refusal leaks, raw wikitext templates). Causes `vale` to exit `1`.
- **`warning`** — strong lexical, structural, or formatting tells (chat
  correspondence, source-availability hedging, puffery, high-signal AI
  vocabulary, canned media/notability attribution, trailing `-ing` commentary,
  weasel attribution, negative parallelisms, formulaic conclusions, `X refers to`
  leads, decorative emoji in headings or lists).
- **`suggestion`** — context-dependent patterns worth checking in clusters
  (2026+ AI-favored vocabulary, promotional adjectives, copula avoidance, vague
  association phrases, PR-clerk assurance phrasing, curly quotes, title-case
  headings).

When intentionally quoting bad AI examples in documentation, wrap only the
quoted specimen in `<!-- vale off -->` and `<!-- vale on -->`.

---

<!-- vale off -->

## What to avoid (and how to rewrite it)

### 1. Unambiguous artifacts and markup leaks (`AISigns.Placeholders`)

Never leave template slots, chatbot UI tokens, tracking query strings, or
cross-markup syntax in committed text:

- **Unfilled placeholders & draft notes:** `INSERT_URL`, `[INSERT CITATION]`,
  `2026-XX-XX`, `<!-- WIKIPEDIA DRAFT -->`, `<!-- SUBMISSION NOTES -->`.
- **Chatbot citation & rendering bugs:** `contentReference[oaicite:0]`,
  `oai_citation`, `turn0search0`, `[[[https://...`, `:::writing{`, `[cite: 1]`,
  `[cite_start]`, `ppl-ai-file-upload`, `attached_file:`, `grok_card`.
- **AI link tracking parameters:** strip `utm_source=chatgpt.com`,
  `utm_source=openai`, `utm_source=copilot.com`, `utm_source=perplexity`,
  `utm_source=claude.ai`, and `referrer=grok.com` from every URL.
- **Model self-reference & cutoff disclaimers:** `As an AI language model`,
  `As a large language model`, `As of my last knowledge update`.
- **Markup cross-contamination:** MediaWiki syntax (`{{DEFAULTSORT:...}}`,
  `{{AfC submission|...}}`, `[[Category:...]]`) pasted into Markdown, or
  Markdown syntax (`#` headings, `**bold**`, reversed `[https://...](label)`
  links, ```` ```wikitext ```` fences) pasted into MediaWiki.

### 2. Chatbot correspondence & hedging disclaimers (`ChatLeakage`, `SentenceInitialChat`, `HedgingDisclaimers`)

Strip conversational framing aimed at a prompt author and meta-commentary about
what your search results did or did not contain:

- **Collaborative chatter:** `Certainly!`, `Of course!`, `I hope this helps`,
  `You're absolutely right!`, `Would you like me to...`, `let me know if you'd like`,
  `a more detailed breakdown`, `Here's a template for your...`, `Delete this section before submission`,
  `verify ... before publishing/submitting`, `In this section, we will discuss...`.
- **Source-availability hedging (major late-2026 tell):** `While specific details are limited/scarce...`,
  `not widely available/documented/disclosed`, `in the provided/available sources`,
  `in the available search results`, `based on available information`,
  `should be treated/presented as a claim rather than`, `does not by itself establish`.
  If a detail is unknown, omit speculation and state only what is documented.
- **Didactic throat-clearing:** `It is important to note that`,
  `It is worth noting that`, `It is crucial to differentiate`,
  `It's important to remember that`. Delete the prefix and keep the clause.

### 3. Puffery, canned notability, and superficial `-ing` tails (`PufferyAndLegacy`, `PromotionalLanguage`, `NotabilityAndAttribution`, `SuperficialParticiple`, `WeaselAttribution`)

LLMs default to upbeat brochure tone and tack editorializing participles onto
ordinary facts:

- **Inflated significance & legacy:** `is a testament to`, `plays a crucial/pivotal/vital role`,
  `underscores its importance`, `highlights its significance`, `reflects broader trends`,
  `setting the stage for`, `marks/represents a shift`, `key turning point`,
  `evolving landscape`, `rich tapestry`, `indelible mark`, `deeply rooted in`,
  `this distinction matters because`.
- **Brochure vocabulary:** `nestled in`, `in the heart of`, `breathtaking`,
  `bustling`, `beacon of`, `groundbreaking`, `cutting-edge`, `game-changer`,
  `seamlessly`, `world-class`, `renowned for its`.
- **Canned notability & primary-source emphasis (major late-2026 tell):**
  `independent coverage`, `local/regional/national media outlets`, `trade publications`,
  `maintains an active/strong digital presence`, `public records/filings/official listings identify X as`,
  `shaped conversations/discussions about`. Cite the specific publication or record directly.
- **Trailing `-ing` superficial analysis:**
  - Bad: `The runner reuses a warm Chromium process, highlighting its commitment to fast test execution and fostering developer productivity.`
  - Good: `The runner reuses a warm Chromium process, cutting per-test startup time by 1.4 s.`
- **Weasel attribution:** `Observers have cited`, `Experts argue`, `Some critics argue`,
  `Industry reports suggest`, `several sources note` (or writing `such as` right
  before an exhaustive list). Name who said it and where, or cut the claim.

### 4. Overused AI vocabulary across model eras (`AIVocabulary`, `AIVocabulary2026`)

One word from these lists in a technical file can be coincidence; a cluster in
one paragraph is a strong AI tell. Note literal technical exceptions (for
example, a Python leading `_` underscore is literal, whereas figurative
"underscores the need" is AI-ese; synonyms of an overused word are not
automatically overused):

- **2023–2024 cluster:** `Additionally` (especially starting sentences), `boasts`,
  `bolstered`, `crucial`, `delve`, `emphasizing`, `enduring`, `garner`,
  `interplay`, `intricate`/`intricacies`, `landscape` (abstract), `meticulously`,
  `pivotal`, `tapestry` (abstract), `testament`, `underscore` (verb), `valuable`,
  `vibrant`, `deep dive`.
- **2024–2025 cluster:** `align with`, `enhance`, `fostering`, `highlighting`,
  `showcasing`, `robust`, `resonate with`, `valuable insights`.
- **2026+ cluster:** `challenge`, `clearer`, `dependable`, `echoed`, `foster`,
  `leverage`, `matters`, `multifaceted`, `practical`, `prioritize`, `quietly`,
  `steady`, `universally`—often paired with monotonous 8–20 word sentences.
- **Model-specific quirks:** unprompted overuse of `causal`, `empirical`,
  `correlate`/`correlates with`, and figurative `underscore`.

### 5. Copula avoidance, vague association, and formulaic contrast (`CopulaAvoidance`, `TitleRefersTo`, `VagueAssociation`, `NegativeParallelism`, `OutlineConclusions`)

- **Use `is`, `are`, and `has`:** replace `serves as a`, `stands as a`,
  `functions/operates as a`, `marks/represents a`, `boasts/features/maintains/offers a`,
  and `holds the distinction of being` with `is` or `has`. Do not start a
  lead sentence with `"Browser session" refers to...` when describing the thing
  itself (`A browser session manages...` or `BrowserSession is...`).
- **Replace vague association (major late-2026 tell):** `in connection with`,
  `connected with`, `in association with`, `associated with` hide what actually
  happened. Write the concrete link (`calls`, `inherits from`, `funded by`,
  `raises on`).
- **Drop negative parallelisms:** `not just X, but Y`, `not only X, but also Y`,
  `It's not X—it's Y`, `isn't just a wrapper—it's a runtime`. State what the
  subject does without staging a fake misconception.
- **Watch the rule of three:** strings of three parallel adjectives or phrases
  (`fast, modular, and extensible`) repeated across paragraphs—or tucked into
  short commit messages and PR summaries—read as machine polish.
- **Cut canned conclusions:** `Despite its ... faces several challenges`,
  `Despite these challenges`, `Challenges and Legacy`, `Future Outlook`,
  `In summary,`, `In conclusion,`. Stop when the last technical point ends.

### 6. Formatting, headings, and punctuation (`TitleCaseHeadings`, `EmojiHeadings`, `EmojiLists`, `CurlyQuotes`)

- **Sentence-case headings:** write `## Configure browser timeouts` rather than
  `## Configure Browser Timeouts` (keep proper nouns and acronyms capitalized:
  `BrowserSession`, `CDP`, `MCP`, `Python`, `WebSocket`).
- **No decorative emoji in headings or lists:** avoid `## 🚀 Quickstart` or
  `- ✅ Automatic retries`.
- **Straight ASCII quotes:** use `"` and `'`, not curly `“ ” ‘ ’`.
- **Restrain boldface and vertical `- **Label**: text` lists:** do not bold
  phrases mid-sentence for emphasis, leave unpaired `**` asterisks, repeat `#`
  level-1 titles throughout a single-topic document, or turn every short
  explanation into a bulleted `- **Header**: sentence` list when a plain
  paragraph or table reads better.

<!-- vale on -->

---

## Beyond word lists: citations, PR text, and false-positive discipline

### Verify citations and external links

Automated prose rules cannot verify whether a source is real. Check manually for:

- **Broken or fabricated links** returning `404` or pointing to nonexistent domains,
  while distinguishing mangled/truncated URLs or paywalled library links.
- **Invalid or mismatched identifiers:** check DOI and ISBN syntax/checksums and
  confirm that every DOI, arXiv ID, or PubMed ID resolves to the exact paper and
  claim cited—LLMs routinely attach real DOIs from unrelated papers to invented
  bibliographic entries.

### Commit messages, PR descriptions, and review comments (`AISigns.EditSummaryTone`)

Avoid clerk-like assurance language (`ensured that the content adheres`,
`streamlined for clarity`, `improved clarity and flow`, `neutral and encyclopedic`,
`carefully reviewed the sources`, `If there are specific issues, please point them out`).
State what changed, which files or behaviors moved, and how it was tested.

### Positive habits of human technical writing (and breaking flat AI rhythm)

Statistical detectors still flag drafts with zero banned words when every
sentence sits in a uniform 16-to-24-word groove or when ideas are stacked as
`- **Bold label**: ...` bullets. Empirical comparisons show human-written
reference prose uses:

- **Genuine sentence-length variance (`CV >= 0.35`):** mix short 4-to-10-word
  declarative sentences (`>= 8%` of sentences) with longer 32+ word technical
  clauses; never let four consecutive sentences stay within a 6-word band.
- **Connected paragraphs instead of assistant listicles:** write full paragraphs
  in essays, papers, and explanations; reserve bullet lists for true inventories
  or CLI flags, and drop horizontal `---` section dividers in prose.
- **Simple `is`/`has` clauses and plain verbs:** `there is a`, `it has a`, and
  direct verbs (`wrote`, `moved`, `used`, `tried`) over formal substitutes, plus
  finite clauses instead of comma-led `-ing` tails.
- **The deletion test on AI edits:** AI copyediting dilutes content-word density
  with transition glue. Cross out every word added during an edit—if the
  sentence still holds its meaning, delete the added word.
- **Author voice calibration (`voice-builder` / `unslop`):** extract a
  `voice.md` profile from 3-5 pre-2023 samples by the author before drafting.
- **Zero character spoofing:** never insert zero-width spaces or Cyrillic/Greek
  homoglyphs to game detectors (`rhythm_audit.py` treats them as hard errors).

### Do not treat weak or historical signals as proof on their own

- **Em-dashes (`—`):** heavily overused by LLMs from 2022 through September 2026,
  less common in newer models, and normal in human punctuation. Do not ban every
  em-dash; only trim them when several sentences in a row lean on dash asides.
- **Clean grammar, formal register, mixed technical/casual tone, or isolated
  transitions** (`However,`, `Consequently,`) are normal in human engineering and
  academic writing and are not reliable AI indicators by themselves.
