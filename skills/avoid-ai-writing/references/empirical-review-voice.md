# Empirical review & academic abstract voice (`empirical-review-voice`)

Built following `skills/voice-builder/SKILL.md` from the user-supplied pre-ChatGPT
empirical literature-review abstract (1990-2019 Asian otter scoping review, 301
words, 11 sentences; measured `0` `AISigns` hits, `0.0` `-ing` participle clauses,
`0.0` em-dashes, `0.58` lexical density, `3.3/100w` nominalizations).

## 1. When this applies

Apply this voice whenever drafting or revising academic abstracts, literature
reviews, bibliometric or scoping surveys, empirical methods/results sections, and
scientific research summaries—unless the user supplies a different `voice.md`
file. Do not force this register onto short CLI docstrings, commit messages, or
casual chat replies.

## 2. Stance

- **Mixed active `we` + corpus-focused passive:** Use plain first-person plural
  (`we`, `our`) when stating scope, review findings, and recommendations, and use
  plain passive voice when the dataset or publications are the grammatical topic:
  - Active framing/findings: `"Here, we review..."`, `"Our review documents..."`,
    `"Overall, our review shows that..."`, `"We also found that..."`,
    `"We recommend that..."`.
  - Corpus/methods passive: `"A total of 244 original research papers were retrieved..."`,
    `"Publications were analyzed using..."`, `"A persistent geographical bias was observed..."`.
- **Direct, unvarnished epistemic tone:** Assume a domain-literate reader. State
  gaps and data shortages plainly (`"information on ... is limited"`, `"more research is needed for less studied..."`) without melodrama or promotional adjectives.

## 3. Paragraphs and sentences

- **Open with a concrete domain ratio or count, never throat-clearing:** Start
  directly with the measurable scope of the subject (shape: `"Asia is home to five of the 13 species of..."`), not `"In recent years, increasing attention has been paid to..."`.
- **Sentence-length spread (`12` to `43` words, `CV ~ 0.37`):** Alternate compact
  12-to-18-word anchor claims (`"Asia is home to five of the 13 species..."`,
  `"Our review documents a notable increase..."`, `"Baseline surveys are the most common studies, followed by..."`) with 30-to-42-word inventory sentences that pack named statistical tests, regional percentages, or taxonomic examples.
- **Zero comma-led `-ing` commentary tails (`0.0 / 100 sentences`):** Never end a
  factual sentence with `, highlighting...`, `, underscoring...`, or `, reflecting...`. Express purpose with a plain `to` infinitive (`"to detect trends in thematic and geographic focus"`, `"to improve our understanding of..."`) or start a new finite sentence (`"We also found that..."`).

## 4. Reasoning, numbers, and uncertainty

- **Numbers carry the argument:** Pair every trend or bias claim with exact
  counts, years, and subgroup shares in the same sentence (`"from 1990 to 2019"`,
  `"A total of 244 original research papers"`, `"after 2005"`, `"where 32% of the total papers come from ... and 25% from ... with fewer papers from ... and no papers from ..."`).
- **Name exact analytical tools:** List the actual statistical tests and models
  used (`"descriptive statistics, line graphs, Kendall's tau b coefficient, Kruskal-Wallis test, Wilcoxon rank sum test and a generalized linear model"`) instead of umbrella phrases like `"comprehensive statistical analyses"`.
- **Rank themes in plain descending order:** Use `"X are the most common studies, followed by studies on A, B, C, D and E."`

## 5. Structural moves (6-move abstract / review summary arc)

1. **Domain baseline:** Countable proportion or scope of the subject in one brisk sentence.
2. **Gap contrast:** `"While studies on ... have increased ..., the focus and pattern of research in ... have not been analyzed..."`
3. **Review window & objective:** `"Here, we review the ... literature published ... from YYYY to YYYY to ..."` (keep to at most two `to` clauses so the main verb is not buried).
4. **Corpus & methods:** Sample size (`"A total of N ... were retrieved..."`) followed by named statistical/classification methods.
5. **Quantitative & thematic findings:** Temporal inflection point -> subgroup/regional percentages (including zero-count blind spots) -> ranked themes -> `"Overall, our review shows that..."` + `"We also found that..."` naming specific under-studied cases with formal identifiers in parentheses.
6. **Ordered practical recommendation:** Close with `"We recommend that more studies be carried out in ..."` specifying *where* and *in what sequence* (`first ... and then ...`), grounded in concrete domain pressure.

## 6. Punctuation and diction signature

- **No serial (Oxford) comma:** Omit the comma before `and` in plain lists
  (`"conservation, trade and disease"`, `"status, distribution and trends"`,
  `"Wilcoxon rank sum test and a generalized linear model"`).
- **Zero em-dashes and zero semicolons:** Join clauses with `while`, `where`,
  `with`, `as well as`, `and`, or a period.
- **Parentheses for technical identifiers only:** Reserve `(...)` for Latin
  binomials, gene/model symbols, abbreviations, or exact test statistics—never
  for chatty side remarks.
- **Plain, recurring academic qualifiers:** Prefer `notable`, `persistent`,
  `most common`, `less studied`, `potential impacts`, and `limited` (avoid
  repeating `limited` in back-to-back sentences; alternate with `scarce` or
  `sparse`).

## 7. Boundary: what to keep vs. what NOT to imitate

- **Never copy sample subject matter:** Otters, Asian subregions, 1990-2019 dates,
  and the named statistical tests belong to the source paper—never carry its
  facts, species, or numbers into another topic.
- **Do not imitate OCR corruption or grammatical agreement errors:** The raw PDF
  extract contained scanner artifacts (`from1990`, `Ourreview`, `Asiarotter`,
  `weIl`, `Kendell's`, `Wilcooxon`) and L2 grammar slips (`have been increased`
  for `have increased`, `lesser papers` for countable `fewer papers`, singular
  `is` on a compound subject, and compressing `"data on status ... are limited"`
  into `"the status ... is limited"`). Write clean, grammatical English while
  keeping the unadorned diction, punctuation, and sentence architecture above.

<!-- vale off -->

## 8. Source specimen (OCR line-wrap & spelling typos normalized; syntax preserved)

> Asia is home to five of the 13 species of otters found around the world. While
> studies on the otter have been increased considerably over the years, the focus
> and pattern of research in Asian Otter has not been analyzed properly. Here, we
> review the English literature published online on Asian otter species from 1990
> to 2019 to portray trends and current state of research in otters to identify
> research gaps and suggest future research directions.
>
> A total of 244 original research papers were retrieved from online sources and
> categorized by research themes. Publications were analyzed using descriptive
> statistics, line graphs, Kendall's tau b coefficient, Kruskal-Wallis test,
> Wilcoxon rank sum test and a generalized linear model to detect trends in
> thematic and geographic focus. Our review documents a notable increase in the
> number of publications in Asian otter species after 2005. A persistent
> geographical bias was observed in the published studies where 32% of the total
> papers come from South Asia and 25% from South East Asia with lesser papers
> from Western Asia and no papers from Central Asia. Baseline surveys are the
> most common studies, followed by studies on ecology, genetics, conservation,
> trade and disease.
>
> Overall, our review shows that the status, distribution and trend of Asian
> otter population is still limited and more research is needed for less studied
> otter species, such as the hairy-nosed otter (Lutra sumatrana) and Pacific
> populations of the sea otter (Enhydra lutris). We also found that information
> on the potential impacts of climate change on otter species, and taxonomy as
> well as phylogenetic relationships among Asian otters is limited. We recommend
> that more studies be carried out in regions of Western Asia and Central Asia
> firstly on status and distribution and then on their ecology to improve our
> understanding of otter species in the face of increasing impacts on their
> habitats.

<!-- vale on -->

## 9. Change log

- `2026-12-02`: Initial profile extracted from user-provided empirical review abstract.
