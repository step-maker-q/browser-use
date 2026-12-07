# Empirical review & academic abstract voice (`empirical-review-voice`)

Built following `skills/voice-builder/SKILL.md` from two verified `0% AI`
specimens supplied and validated by the user:
1. Pre-ChatGPT conservation scoping-review abstract (1990-2019 Asian otters,
   301 words, 11 sentences; `0` `AISigns` hits, `0.0` `-ing` clauses, `0.0`
   em-dashes, `0.58` lexical density, `3.83%` `'the'` share).
2. Food-science pickled-vegetable literature-review abstract (2009-2025, 38
   papers, 174 words, 8 sentences; `0.61` lexical density, `7.39%` `'the'`
   share, `4.55%` `be/have` share, `18.75%` core function-word share, `0` LLM
   contrast pivots).

## 1. When this applies

Apply this voice by default whenever drafting or editing academic abstracts,
literature reviews, bibliometric or scoping surveys, empirical methods/results
sections, and scientific research summaries, unless the user supplies another
`voice.md` file. Do not force this register onto short CLI docstrings, commit
messages, or casual chat replies.

## 2. Stance and surgical-edit rule

- **Plain corpus-passive + existential `There are` + direct `we`:** Let the
  papers, raw materials, or volatile profiles serve as the grammatical subject
  (`"In this paper, 38 papers from 2009 - 2025 ... are reviewed"`,
  `"Volatile profiles were generally obtained via ... and then analysed using..."`,
  `"Most of the papers relate to..."`, `"Root, bamboo shoot and citrus pickles had fewer papers"`),
  paired with plain `There are` gap statements (`"There are some single-product studies which list ... but there are not many that compare..."`)
  and direct `we` / `our` when stating authorial recommendations.
- **Generous definite `'the'` and unpacked `of`/`about` phrases:** Put `'the'`
  in front of plural/mass domain subjects (`"the direct starter trials"`,
  `"The pure starter additions"`, `"In the pickled chili"`, `"in the brine samples"`)
  and unpack noun stacks with `of` or `about` (`"papers from 2019-2025 about the microbiota of Chinese pickles"`,
  `"in the jars of aged radish"`, `"the addition of Lactobacillus plantarum"`,
  `"were less represented in the number of papers"`).
- **Natural word & root repetition within the same sentence:** Allow words like
  `samples ... samples`, `Surface ... on the surface`, `studies ... is studied`,
  and `paper ... papers` to repeat naturally without synonym-swapping.
- **Mixed present/past literature-reporting tenses & standard study passives:**
  Alternate general present (`are prevalent`, `is studied`, `make it more evident`,
  `influence`) with study past (`were identified`, `was observed`, `were less represented`,
  `were used to study`, `decreased`), and use compact telegraphic parenthetical
  tags (`(genera)`, `(6% salt)`, `(major odourant)`).
- **Surgical word-only editing on user or humanized drafts:** When revising text
  that the user drafted or passed through a paraphraser, fix **only** factual or
  method mismatches, typos, broken slashes, and nomenclature errors. Never
  smooth surrounding prepositions (`depending upon`, `via`), word repetitions
  (`In this paper, 38 papers...`), or short declarative endings back into
  high-probability LLM phrasing.

## 3. Low-predictability syntax & function-word envelope

- **Preserve natural function-word and article density (`'the'` `3.5%-7.5%`,
  `be/have` `2.0%-5.0%`, core function words `16%-21%`, lexical density
  `0.58-0.65`):** Never strip definite articles or pack 4-to-6 bare plural
  noun stacks into one compressed sentence (`"regional pickles"`,
  `"odor-active markers"`, `"processing bottlenecks"`, `"commercial production"`).
  Write out normal determiners and `is / are / were / had` clauses (`"the aroma chemistry is quite different depending upon the raw material and the type of brine used"`,
  `"the volatiles found in the various regions"`, `"had fewer papers"`).
- **Allow natural root-word repetition in a short window:** Do not cycle
  synonyms (`paper -> studies -> literature -> publications`) just to avoid
  repeating a noun (`"In this paper, 38 papers from 2009 - 2025 ... are reviewed"`,
  `"Most of the papers..."`, `"had fewer papers"`).
- **Plain clausal verbs instead of polished editorial infinitives:** Prefer
  `"are reviewed to look at what methodologies were used"`, `"relate to"`,
  `"is quite different depending upon"`, and `"determines"` over compressed
  editorial verbs (`"varies sharply"`, `"cataloged"`, `"fix"`, `"elucidate"`).
- **Fold secondary method lists into a `"with [X] used for [Y]"` clause tail:**
  Instead of writing two symmetrical passive sentences in a row, attach
  companion methods in one compact tail (`"Volatile profiles were generally obtained via HS-SPME or SDE and then analysed using GC-MS, GC-O, HS-GC-IMS and e-nose, with V3-V4 16S rRNA, HPLC, PCA and O2PLS used for bacteria and non-volatiles."`).
- **Sentence-length spread (`7` to `42` words, `CV >= 0.37`):** Pair 25-to-38-word
  inventory sentences with blunt 7-to-12-word closing statements
  (`"Root, bamboo shoot and citrus pickles had fewer papers."`,
  `"The raw plant determines the major odour class."`).
- **Zero comma-led `-ing` commentary tails (`0.0 / 100 sentences`) and zero
  stacked LLM pivots:** Never end a factual clause with `, highlighting...` or
  `, underscoring...`, and do not chain LLM contrast/framing words (`across`
  repeated across sentences, `whereas`, `yet`, `alongside`, `sharply`,
  `markedly`, `unless`).

## 4. Reasoning, numbers, and domain shorthand

- **Numbers and exact acronyms carry the argument:** State exact corpus counts,
  year spans (`2009 - 2025` or `1990 to 2019`), subgroup shares, and named
  instruments/tests (`HS-SPME`, `SDE`, `GC-MS`, `GC-O`, `HS-GC-IMS`, `e-nose`,
  `V3-V4 16S rRNA`, `HPLC`, `PCA`, `O2PLS`, `Kendall's tau b`, `GLM`).
- **Asymmetric singular/plural mass lists & lab shorthand:** Real domain prose
  mixes mass singulars with plurals and uses standard lab shorthand
  (`"fresh brassicas, chili, radish, shoot and citrus"`,
  `"volatile precursors, odourants and bacterial starter"`, `"e-nose"`,
  `"non-volatiles"`) rather than forcing uniform plural symmetry on every item.

## 5. Structural moves (abstract / review summary arc)

1. **Process or domain baseline:** How raw inputs become the product or how many
   taxa/items exist in the region, followed by a short sentence on what drives
   variation (`"The aroma chemistry is quite different depending upon..."`).
2. **Existential gap contrast:** `"There are some single-product studies which list ... but there are not many that compare ... for each of the products."`
3. **Review window & plain purpose:** `"In this paper, N papers from YYYY - YYYY on ... are reviewed to look at what methodologies were used, the ... and the ..."`
4. **Extraction & companion methods:** Primary extraction/detection workflow
   via `via` / `using`, plus `"with [companion tools] used for [secondary targets]"`.
5. **Corpus distribution & blunt takeaway:** `"Most of the papers relate to ..."`
   followed immediately by a 7-to-10-word minority-group count (`"X, Y and Z had fewer papers."`)
   and a 7-to-10-word causal takeaway (`"The raw plant determines the major odour class."`),
   plus quantitative findings and practical limits where full results are reported.

## 6. Punctuation and diction signature

- **No serial (Oxford) comma:** Omit the comma before `and` in lists
  (`"brassicas, chili, radish, shoot and citrus"`, `"paocai, suancai and yancai"`).
- **Zero em-dashes and zero semicolons:** Use `and`, uncomma'd `but` in
  mid-length contrasts, `with`, `via`, or a full stop. Spaced en-dashes in year
  ranges (`2009 - 2025` / `2009 – 2025`) are acceptable in journal-style prose.
- **Post-posed parenthetical category labels and binomials:** Instead of
  introducing examples with `"namely X, Y and Z"`, name the items first and put
  the category or taxonomic gloss in parentheses at the end:
  `"paocai, suancai and yancai (regional multi-vegetable brines)"`,
  `"the bacteria (genera)"`, `"on pickled vegetables in China (and other fermented foods)"`,
  `"cruciferous vegetables (Brassica juncea and Brassica napus)"`.
- **Consistent spelling within a document:** Keep UK (`analysed`, `odourants`,
  `odour`, `flavour`) or US spelling consistent from start to finish; default
  to UK `-ise`/`-our` for food-science review drafts unless the target venue
  specifies US spelling.

## 7. Boundary: what to keep vs. what NOT to imitate

- **Never copy sample subject matter:** Otters, pickled brassicas, year spans,
  and named instruments belong to their source corpora; never carry those facts
  into unrelated topics.
- **Keep technical accuracy clean:** Do not merge DNA/non-volatile assays (`16S rRNA`,
  `HPLC`) into a claim about volatile extraction, do not leave 8-item `/` slash
  chains or `"etc."` in formal manuscripts, write full valid binomials
  (`Brassica juncea and Brassica napus`, not `Brassica juncea/napus`), and do
  not copy OCR typos (`suancui`, `Wilcooxon`).

<!-- vale off -->

## 8. Source specimens

### Specimen A — Food-science literature review (verified `0% AI` after surgical method cleanup)

> In traditional Chinese pickled vegetable products, fresh brassicas, chili,
> radish, shoot and citrus can be converted into a shelf-stable product via
> either spontaneous or back-slopping fermentation. The aroma chemistry is quite
> different depending upon the raw material and the type of brine used. There
> are some single-product studies which list the volatiles found in the various
> regions but there are not many that compare the volatile precursors, odourants
> and bacterial starter for each of the products. In this paper, 38 papers from
> 2009 – 2025 on pickled vegetables in China (and other fermented foods) are
> reviewed to look at what methodologies were used, the odourants and the
> bacteria (genera). Volatile profiles were generally obtained via HS-SPME or
> SDE and then analysed using GC-MS, GC-O, HS-GC-IMS and e-nose, with V3-V4 16S
> rRNA, HPLC, PCA and O2PLS used for bacteria and non-volatiles. Most of the
> papers relate to cruciferous vegetables (Brassica juncea and Brassica napus),
> chili (Capsicum frutescens) and paocai, suancai and yancai (regional
> multi-vegetable brines). Root, bamboo shoot and citrus pickles had fewer
> papers. The raw plant determines the major odour class.

### Specimen B — Food-science microbiota & starter paragraph (verified `0% AI` after surgical cleanup)

> As seen in the 16S rRNA papers from 2019-2025 about the microbiota of Chinese
> pickles, Lactobacillus and Pediococcus bacteria (genera) are prevalent in the
> brine samples, accounting for 89.9% of the reads in regional cabbage and
> radish samples. Surface yeasts such as Pichia and Candida were identified in
> the jars of aged radish (6% salt) where a film was observed on the surface and
> the brine pH increased. In most of the sequencing studies, the statistical
> relationship between the bacteria and the acids, esters and phenols is studied
> using O2PLS and PCA for the correlation plots. However, the direct starter
> trials were less represented in the number of papers. The pure starter
> additions make it more evident which strain produces specific products. Four
> strains of Levilactobacillus spicheri from Guangdong sour bamboo shoot were
> used to study the production of lactic acid, acetic acid and 25.67-143.87
> mg/kg of p-cresol (major odourant). In the pickled chili (Paojiao, 6% salt),
> the addition of Lactobacillus plantarum BNCC194165 decreased the nitrite peak
> and shortened the 24-day fermentation process. Salt content and post-pickling
> heat treatment influence residual contents in vegetables.

### Specimen C — Pre-ChatGPT conservation scoping review (OCR typos normalized; syntax preserved)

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
- `2026-12-02`: Updated with verified low-predictability food-science review style (natural root-word repetition, function-word/`'the'`/`be-have` envelope, post-posed parenthetical category labels, `"with [X] used for [Y]"` method tails, mixed singular/plural mass lists, zero LLM pivot stacking, and surgical word-only editing rule).
