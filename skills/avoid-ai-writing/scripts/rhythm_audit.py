#!/usr/bin/env python3
"""Audit prose burstiness, syntactic density, assistant layout, and character spoofing.

Complements Vale (`styles/AISigns/`) and `skills/sciwrite-prose/scripts/prose_audit.py`
by measuring document-level statistical and structural signals documented in peer-reviewed
studies of LLM vs. human writing (Reinhart et al. PNAS 2025; Desaire et al. 2023;
Munoz-Ortiz et al. 2024; Shan et al. 2026).
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

FUNCTION_WORDS = frozenset(
	{
		'a',
		'about',
		'above',
		'across',
		'after',
		'again',
		'against',
		'all',
		'almost',
		'along',
		'already',
		'also',
		'although',
		'always',
		'am',
		'among',
		'an',
		'and',
		'another',
		'any',
		'anyone',
		'anything',
		'are',
		'around',
		'as',
		'at',
		'be',
		'became',
		'because',
		'become',
		'becomes',
		'been',
		'before',
		'being',
		'below',
		'between',
		'both',
		'but',
		'by',
		'can',
		'cannot',
		'could',
		'did',
		'do',
		'does',
		'doing',
		'done',
		'down',
		'during',
		'each',
		'either',
		'else',
		'enough',
		'even',
		'ever',
		'every',
		'few',
		'for',
		'from',
		'further',
		'get',
		'gets',
		'got',
		'had',
		'has',
		'have',
		'having',
		'he',
		'her',
		'here',
		'hers',
		'herself',
		'him',
		'himself',
		'his',
		'how',
		'however',
		'i',
		'if',
		'in',
		'into',
		'is',
		'it',
		'its',
		'itself',
		'just',
		'least',
		'less',
		'let',
		'like',
		'many',
		'may',
		'me',
		'might',
		'more',
		'moreover',
		'most',
		'much',
		'must',
		'my',
		'myself',
		'near',
		'neither',
		'never',
		'no',
		'nor',
		'not',
		'nothing',
		'now',
		'of',
		'off',
		'often',
		'on',
		'once',
		'one',
		'only',
		'onto',
		'or',
		'other',
		'others',
		'ought',
		'our',
		'ours',
		'ourselves',
		'out',
		'over',
		'own',
		'per',
		'perhaps',
		'quite',
		'rather',
		'really',
		'same',
		'several',
		'shall',
		'she',
		'should',
		'since',
		'so',
		'some',
		'someone',
		'something',
		'sometimes',
		'still',
		'such',
		'than',
		'that',
		'the',
		'their',
		'theirs',
		'them',
		'themselves',
		'then',
		'there',
		'therefore',
		'these',
		'they',
		'this',
		'those',
		'though',
		'through',
		'thus',
		'to',
		'too',
		'toward',
		'towards',
		'under',
		'unless',
		'until',
		'up',
		'upon',
		'us',
		'very',
		'via',
		'was',
		'we',
		'were',
		'what',
		'whatever',
		'when',
		'where',
		'whether',
		'which',
		'while',
		'who',
		'whom',
		'whose',
		'why',
		'will',
		'with',
		'within',
		'without',
		'would',
		'yet',
		'you',
		'your',
		'yours',
		'yourself',
	}
)

ZERO_WIDTH_RE = re.compile(r'[\u200b\u200c\u200d\u2060\ufeff]')
MIXED_SCRIPT_WORD_RE = re.compile(
	r'\b(?=[A-Za-z\u0370-\u03ff\u0400-\u04ff]*[A-Za-z])'
	r'(?=[A-Za-z\u0370-\u03ff\u0400-\u04ff]*[\u0370-\u03ff\u0400-\u04ff])'
	r'[A-Za-z\u0370-\u03ff\u0400-\u04ff]+\b'
)
FENCED_CODE_RE = re.compile(r'(?ms)^(`{3,}|~{3,}).*?^\1[ \t]*$')
FRONTMATTER_RE = re.compile(r'\A---\n.*?\n---\n', re.DOTALL)
HTML_COMMENT_RE = re.compile(r'<!--.*?-->', re.DOTALL)
INLINE_CODE_RE = re.compile(r'`[^`\n]+`')
MD_LINK_RE = re.compile(r'\[([^\]]+)\]\([^)]+\)')
BOLD_LABEL_BULLET_RE = re.compile(r'^\s*(?:[-*+]|\d+\.)\s+\*\*[^*\n]{2,60}\*\*\s*[:—-]')
BULLET_LINE_RE = re.compile(r'^\s*(?:[-*+]|\d+\.)\s+\S')
HR_LINE_RE = re.compile(r'^\s*(?:-{3,}|\*{3,}|_{3,})\s*$')
WORD_RE = re.compile(r"[A-Za-z][A-Za-z'-]*")
NOMINAL_RE = re.compile(r'\b[A-Za-z]{4,}(?:tion|sion|[m]ent|ance|ence|ity|ness)s?\b', re.IGNORECASE)
PARTICIPLE_CLAUSE_RE = re.compile(r'[,;]\s+[A-Za-z]{4,}ing\b')
ABBREV_RE = re.compile(r'\b(?:e\.g|i\.e|et al|Fig|Figs|Eq|Eqs|Dr|Mr|Ms|Prof|vs|cf|No|Vol|pp)\.', re.IGNORECASE)
BE_HAVE_VERBS = frozenset({'is', 'are', 'was', 'were', 'be', 'been', 'being', 'has', 'have', 'had'})
LLM_PIVOT_WORDS = frozenset({'across', 'alongside', 'however', 'markedly', 'sharply', 'together', 'unless', 'whereas', 'yet'})
IMPERSONAL_CLICHE_RE = re.compile(
	r'(?i)\b(?:'
	r'overall,\s+these\s+studies\s+show\s+that'
	r'|are\s+still\s+major\s+problems'
	r'|were\s+determined\s+using\b'
	r'|more\s+(?:work|studies|research)\b[^.!?]{0,90}\b(?:is|are)\s+needed\b'
	r')|,\s+namely\s+'
)


def _strip_non_prose(raw_text: str) -> str:
	assert isinstance(raw_text, str), 'raw_text must be a string'
	cleaned = FRONTMATTER_RE.sub('', raw_text)
	cleaned = HTML_COMMENT_RE.sub(' ', cleaned)
	cleaned = FENCED_CODE_RE.sub('\n\n', cleaned)
	prose_lines: list[str] = []
	for line in cleaned.splitlines():
		stripped = line.strip()
		if not stripped:
			prose_lines.append('')
			continue
		if stripped.startswith('#') or stripped.startswith('|') or HR_LINE_RE.match(stripped):
			continue
		if BULLET_LINE_RE.match(stripped):
			continue
		line_clean = INLINE_CODE_RE.sub('code', stripped)
		line_clean = MD_LINK_RE.sub(r'\1', line_clean)
		prose_lines.append(line_clean)
	result = '\n'.join(prose_lines)
	assert isinstance(result, str)
	return result


def _split_prose_sentences(prose_text: str) -> list[str]:
	assert isinstance(prose_text, str), 'prose_text must be a string'
	paragraphs = [p.strip() for p in re.split(r'\n\s*\n', prose_text) if p.strip()]
	sentences: list[str] = []
	for para in paragraphs:
		joined = re.sub(r'\s+', ' ', para)
		masked = ABBREV_RE.sub(lambda m: m.group(0).replace('.', '<DOT>'), joined)
		parts = re.split(r'(?<=[.!?])\s+(?=[A-Z"\'(])', masked)
		for part in parts:
			restored = part.replace('<DOT>', '.').strip()
			if len(WORD_RE.findall(restored)) >= 2:
				sentences.append(restored)
	assert isinstance(sentences, list)
	return sentences


def audit_text(raw_text: str, label: str = '<stdin>') -> dict[str, Any]:
	assert isinstance(raw_text, str), 'raw_text must be a string'
	body_no_fm = FRONTMATTER_RE.sub('', raw_text)
	body_no_code = FENCED_CODE_RE.sub('', HTML_COMMENT_RE.sub('', body_no_fm))

	non_empty_lines = [ln for ln in body_no_code.splitlines() if ln.strip()]
	bullet_lines = [ln for ln in non_empty_lines if BULLET_LINE_RE.match(ln)]
	bold_label_bullets = [ln for ln in non_empty_lines if BOLD_LABEL_BULLET_RE.match(ln)]
	hr_count = sum(1 for ln in body_no_code.splitlines() if HR_LINE_RE.match(ln))
	prose_content_lines = [
		ln
		for ln in non_empty_lines
		if not ln.strip().startswith(('#', '|')) and not HR_LINE_RE.match(ln) and not BULLET_LINE_RE.match(ln)
	]

	zero_width_hits = len(ZERO_WIDTH_RE.findall(raw_text))
	mixed_script_words = sorted(set(MIXED_SCRIPT_WORD_RE.findall(body_no_code)))

	prose_text = _strip_non_prose(raw_text)
	sentences = _split_prose_sentences(prose_text)
	sent_lengths = [len(WORD_RE.findall(s)) for s in sentences]

	all_prose_words = [w.lower() for w in WORD_RE.findall(prose_text)]
	total_prose_words = len(all_prose_words)
	all_doc_words = len(WORD_RE.findall(body_no_code))
	em_dash_count = body_no_code.count('\u2014')

	if sent_lengths:
		mean_len = sum(sent_lengths) / len(sent_lengths)
		variance = sum((x - mean_len) ** 2 for x in sent_lengths) / len(sent_lengths)
		stdev_len = math.sqrt(variance)
		cv_len = stdev_len / mean_len if mean_len > 0 else 0.0
		short_ratio = sum(1 for x in sent_lengths if x <= 12) / len(sent_lengths)
		long_ratio = sum(1 for x in sent_lengths if x >= 32) / len(sent_lengths)
	else:
		mean_len = 0.0
		stdev_len = 0.0
		cv_len = 0.0
		short_ratio = 0.0
		long_ratio = 0.0

	monotonous_runs: list[dict[str, Any]] = []
	if len(sent_lengths) >= 4:
		idx = 0
		while idx <= len(sent_lengths) - 4:
			window = sent_lengths[idx : idx + 4]
			if max(window) - min(window) <= 6:
				end = idx + 4
				while end < len(sent_lengths):
					extended = sent_lengths[idx : end + 1]
					if max(extended) - min(extended) <= 6:
						end += 1
					else:
						break
				monotonous_runs.append(
					{
						'start_sentence': idx + 1,
						'count': end - idx,
						'lengths': sent_lengths[idx:end],
						'excerpt': sentences[idx][:100],
					}
				)
				idx = end
			else:
				idx += 1

	openers: list[str] = []
	for s in sentences:
		words = WORD_RE.findall(s)
		if words:
			openers.append(words[0].lower())
	opener_counts = Counter(openers)
	top_opener, top_opener_count = opener_counts.most_common(1)[0] if opener_counts else ('', 0)
	top_opener_ratio = top_opener_count / len(sentences) if sentences else 0.0

	content_words = sum(1 for w in all_prose_words if w not in FUNCTION_WORDS and len(w) > 2)
	lexical_density = content_words / total_prose_words if total_prose_words else 0.0
	the_ratio = (sum(1 for w in all_prose_words if w == 'the') / total_prose_words) if total_prose_words else 0.0
	be_have_ratio = (sum(1 for w in all_prose_words if w in BE_HAVE_VERBS) / total_prose_words) if total_prose_words else 0.0
	pivot_count = sum(1 for w in all_prose_words if w in LLM_PIVOT_WORDS)
	pivot_per_100w = (100.0 * pivot_count / total_prose_words) if total_prose_words else 0.0
	nominal_count = len(NOMINAL_RE.findall(prose_text))
	nominal_per_100w = (100.0 * nominal_count / total_prose_words) if total_prose_words else 0.0
	participle_count = sum(len(PARTICIPLE_CLAUSE_RE.findall(s)) for s in sentences)
	participle_per_100s = (100.0 * participle_count / len(sentences)) if sentences else 0.0
	em_dash_per_1000w = (1000.0 * em_dash_count / all_doc_words) if all_doc_words else 0.0
	bullet_share = len(bullet_lines) / max(1, len(bullet_lines) + len(prose_content_lines))

	alerts: list[dict[str, str]] = []

	if zero_width_hits > 0 or mixed_script_words:
		alerts.append(
			{
				'level': 'error',
				'code': 'character_spoofing',
				'message': (
					f'Found {zero_width_hits} zero-width chars and {len(mixed_script_words)} mixed-script '
					f'homoglyph words ({", ".join(mixed_script_words[:5])}). Remove character-spoofing artifacts.'
				),
			}
		)

	if len(sentences) >= 6 and cv_len < 0.35:
		alerts.append(
			{
				'level': 'warning',
				'code': 'low_burstiness',
				'message': (
					f'Sentence-length CV is {cv_len:.2f} (mean {mean_len:.1f}w, SD {stdev_len:.1f}w across '
					f'{len(sentences)} sentences; target CV >= 0.35). Mix short (<12w) and complex (>32w) sentences.'
				),
			}
		)

	if len(sentences) >= 10 and short_ratio < 0.08:
		alerts.append(
			{
				'level': 'warning',
				'code': 'missing_short_sentences',
				'message': (
					f'Only {short_ratio * 100:.0f}% of prose sentences are <=12 words ({len(sentences)} sentences). '
					'Aligned LLMs suppress short sentences; add direct 4-10 word sentences where points land.'
				),
			}
		)

	for run in monotonous_runs:
		alerts.append(
			{
				'level': 'warning',
				'code': 'monotonous_sentence_run',
				'message': (
					f'{run["count"]} consecutive sentences (starting #{run["start_sentence"]}) stay within a <=6-word '
					f'band {run["lengths"]}: "{run["excerpt"]}..."'
				),
			}
		)

	if len(sentences) >= 8 and top_opener_ratio > 0.35:
		alerts.append(
			{
				'level': 'warning',
				'code': 'repetitive_openers',
				'message': (
					f"'{top_opener}' starts {top_opener_count}/{len(sentences)} prose sentences "
					f'({top_opener_ratio * 100:.0f}%). Vary subject placement and clause openers.'
				),
			}
		)

	if len(sentences) >= 6 and participle_per_100s > 25.0:
		alerts.append(
			{
				'level': 'warning',
				'code': 'excess_participle_clauses',
				'message': (
					f'Comma-led -ing clauses appear at {participle_per_100s:.1f} per 100 sentences '
					'(RLHF models average ~5x human prose). Replace trailing -ing commentary with finite verbs.'
				),
			}
		)

	if total_prose_words >= 100 and nominal_per_100w > 7.5:
		alerts.append(
			{
				'level': 'suggestion',
				'code': 'high_nominalization_density',
				'message': (
					f'Nominalizations (-tion/-ity/-ness suffixes) run {nominal_per_100w:.1f} per 100 words. '
					'Turn abstract nouns back into concrete verbs where possible.'
				),
			}
		)

	if total_prose_words >= 80 and lexical_density < 0.44:
		alerts.append(
			{
				'level': 'suggestion',
				'code': 'low_lexical_density',
				'message': (
					f'Content-word ratio is {lexical_density:.2f}. AI copyediting often dilutes prose with '
					'function-word glue; cut filler transitions that survive a deletion test.'
				),
			}
		)

	if total_prose_words >= 80 and the_ratio < 0.018 and lexical_density > 0.68:
		alerts.append(
			{
				'level': 'warning',
				'code': 'article_stripped_compression',
				'message': (
					f"Definite article 'the' is only {the_ratio * 100:.2f}% with lexical density {lexical_density:.2f} "
					'(human academic prose averages 3.5%-7.5%). Unpack bare-plural noun stacks using normal articles '
					'and plain is/are/were/had clauses.'
				),
			}
		)

	if total_prose_words >= 80 and pivot_per_100w > 3.0:
		alerts.append(
			{
				'level': 'warning',
				'code': 'llm_pivot_clustering',
				'message': (
					f'LLM framing/contrast pivots (across/whereas/yet/alongside/sharply/unless) run '
					f'{pivot_per_100w:.2f} per 100 words ({pivot_count} hits). Replace stacked contrast pivots '
					'with plain clauses (and, but, with, via).'
				),
			}
		)

	impersonal_hits = [m.group(0).strip() for m in IMPERSONAL_CLICHE_RE.finditer(prose_text)]
	if impersonal_hits:
		alerts.append(
			{
				'level': 'warning',
				'code': 'impersonal_ai_cliche',
				'message': (
					f'Found {len(impersonal_hits)} impersonal AI summary/passive pattern(s) '
					f'({", ".join(impersonal_hits[:4])}). Name the researchers or use active "We recommend..." '
					'and end-placed parentheticals instead.'
				),
			}
		)

	if len(bold_label_bullets) >= 4 and len(bold_label_bullets) / max(1, len(non_empty_lines)) > 0.20:
		alerts.append(
			{
				'level': 'warning',
				'code': 'bold_label_listicle',
				'message': (
					f'Found {len(bold_label_bullets)} bold-header list items (`- **Label**: ...`). '
					'Convert assistant-style listicles into connected paragraphs unless writing a reference table.'
				),
			}
		)

	if (len(bullet_lines) + len(prose_content_lines)) >= 12 and bullet_share > 0.60:
		alerts.append(
			{
				'level': 'suggestion',
				'code': 'bullet_heavy_layout',
				'message': (
					f'Bullet items make up {bullet_share * 100:.0f}% of content lines '
					f'({len(bullet_lines)} bullet vs {len(prose_content_lines)} prose lines). '
					'In narrative/academic drafts, prefer full paragraphs.'
				),
			}
		)

	if all_doc_words >= 100 and em_dash_per_1000w > 8.0:
		alerts.append(
			{
				'level': 'suggestion',
				'code': 'high_em_dash_density',
				'message': (
					f'Em-dash density is {em_dash_per_1000w:.1f} per 1,000 words ({em_dash_count} total). '
					'Trim repeated dash asides.'
				),
			}
		)

	report: dict[str, Any] = {
		'label': label,
		'metrics': {
			'prose_words': total_prose_words,
			'prose_sentences': len(sentences),
			'mean_sentence_words': round(mean_len, 2),
			'stdev_sentence_words': round(stdev_len, 2),
			'sentence_length_cv': round(cv_len, 3),
			'short_sentence_ratio_le_12w': round(short_ratio, 3),
			'long_sentence_ratio_ge_32w': round(long_ratio, 3),
			'monotonous_run_count': len(monotonous_runs),
			'top_opener': top_opener,
			'top_opener_ratio': round(top_opener_ratio, 3),
			'lexical_density': round(lexical_density, 3),
			'definite_article_ratio': round(the_ratio, 4),
			'be_have_ratio': round(be_have_ratio, 4),
			'llm_pivots_per_100w': round(pivot_per_100w, 2),
			'nominalizations_per_100w': round(nominal_per_100w, 2),
			'participle_clauses_per_100s': round(participle_per_100s, 2),
			'bold_label_bullets': len(bold_label_bullets),
			'bullet_line_share': round(bullet_share, 3),
			'horizontal_rules': hr_count,
			'em_dashes_per_1000w': round(em_dash_per_1000w, 2),
			'zero_width_chars': zero_width_hits,
			'mixed_script_homoglyphs': mixed_script_words,
		},
		'alerts': alerts,
	}
	assert 'metrics' in report and 'alerts' in report
	return report


def _log_human_report(report: dict[str, Any]) -> None:
	m = report['metrics']
	print(f'Rhythm & structure audit: {report["label"]}')
	print(
		f'  Prose: {m["prose_words"]} words, {m["prose_sentences"]} sentences | '
		f'mean {m["mean_sentence_words"]}w, SD {m["stdev_sentence_words"]}w, CV {m["sentence_length_cv"]} | '
		f'<=12w: {m["short_sentence_ratio_le_12w"] * 100:.0f}%, >=32w: {m["long_sentence_ratio_ge_32w"] * 100:.0f}%'
	)
	print(
		f'  Syntax & layout: lexical density {m["lexical_density"]}, '
		f'nominalizations {m["nominalizations_per_100w"]}/100w, '
		f'-ing clauses {m["participle_clauses_per_100s"]}/100s | '
		f'bold-bullets {m["bold_label_bullets"]}, bullet share {m["bullet_line_share"] * 100:.0f}%, '
		f'em-dashes {m["em_dashes_per_1000w"]}/1kw'
	)
	if not report['alerts']:
		print('  No statistical rhythm or assistant-layout alerts.')
		return
	for alert in report['alerts']:
		print(f'  [{alert["level"]}] {alert["code"]}: {alert["message"]}')


def _build_parser() -> argparse.ArgumentParser:
	parser = argparse.ArgumentParser(
		description='Measure sentence-length burstiness, syntactic density, assistant formatting, and character spoofing.'
	)
	parser.add_argument('path', help="Markdown, LaTeX, or text file to audit, or '-' for stdin.")
	parser.add_argument('--json', action='store_true', help='Emit machine-readable JSON report.')
	parser.add_argument(
		'--strict',
		action='store_true',
		help='Exit 1 if any error or warning alert is raised (default exits 1 only on character_spoofing errors).',
	)
	return parser


def main(argv: list[str] | None = None) -> int:
	args = _build_parser().parse_args(argv)
	if args.path == '-':
		raw_text = sys.stdin.read()
		label = '<stdin>'
	else:
		file_path = Path(args.path)
		if not file_path.is_file():
			print(f'Error: file not found: {file_path}', file=sys.stderr)
			return 2
		raw_text = file_path.read_text(encoding='utf-8')
		label = str(file_path)

	report = audit_text(raw_text, label=label)
	if args.json:
		print(json.dumps(report, indent=2))
	else:
		_log_human_report(report)

	levels = {a['level'] for a in report['alerts']}
	if 'error' in levels:
		return 1
	if args.strict and 'warning' in levels:
		return 1
	return 0


if __name__ == '__main__':
	raise SystemExit(main())
