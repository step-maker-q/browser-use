from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = ROOT / 'vendor' / 'MANIFEST.json'

EXPECTED_REPOS = {
	'ResearchClaudeCodeSkills': 'https://github.com/thurlow-research/ResearchClaudeCodeSkills',
	'literature-review-skill': 'https://github.com/pinshuai/literature-review-skill',
	'awesome-academic-skills': 'https://github.com/O0000-code/awesome-academic-skills',
	'paperseek': 'https://github.com/paperseek/paperseek',
	'awesome-academic-research': 'https://github.com/5ak3t/awesome-academic-research',
	'sd-skills': 'https://github.com/cookjohn/sd-skills',
	'scientific-writing-skills': 'https://github.com/dvdsosa/scientific-writing-skills',
	'claude-skills': 'https://github.com/Gavin-Tao/claude-skills',
	'AI-research-feedback': 'https://github.com/claesbackman/AI-research-feedback',
	'qinyan-academic-skills': 'https://github.com/LeonChaoX/qinyan-academic-skills',
	'awesome-scientific-writing': 'https://github.com/writing-resources/awesome-scientific-writing',
	'vale': 'https://github.com/errata-ai/vale',
	'humanizer': 'https://github.com/blader/humanizer',
	'stop-slop': 'https://github.com/hardikpandya/stop-slop',
	'sepia': 'https://github.com/Nanako0129/sepia',
	'unslop': 'https://github.com/asavvin-pixel/unslop',
}

SKILL_CLI_SCRIPTS = (
	'skills/arxiv/scripts/fetch_arxiv_query.py',
	'skills/openalex/scripts/openalex.py',
	'skills/semantic-scholar/scripts/s2.py',
	'skills/zotero/scripts/zotero.py',
	'skills/zotero-merge-prep/scripts/merge_prep.py',
	'skills/zotero-pdf-to-text/scripts/pdf_to_text.py',
	'skills/zotero-version-upgrade/scripts/upgrade_version.py',
	'skills/sd-export/scripts/push_to_zotero.py',
	'skills/sciwrite-prose/scripts/extract_text.py',
	'skills/sciwrite-prose/scripts/keyword_consistency.py',
	'skills/sciwrite-prose/scripts/numeric_consistency.py',
	'skills/sciwrite-prose/scripts/prose_audit.py',
	'skills/avoid-ai-writing/scripts/rhythm_audit.py',
)


def test_academic_repositories_and_skills_present():
	assert MANIFEST_PATH.is_file()
	manifest = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))
	repos = {entry['name']: entry for entry in manifest['repositories']}
	assert set(repos) == set(EXPECTED_REPOS)

	total_skills = 0
	for name, expected_url in EXPECTED_REPOS.items():
		entry = repos[name]
		assert entry['upstream_url'] == expected_url
		vendor_dir = ROOT / entry['vendor_path']
		assert vendor_dir.is_dir(), f'Missing vendor directory for {name}'
		assert (vendor_dir / 'README.md').is_file(), f'Missing README.md in {vendor_dir}'

		for rel_skill in entry.get('installed_skills', []):
			skill_md = ROOT / rel_skill / 'SKILL.md'
			assert skill_md.is_file(), f'Missing {skill_md}'
			total_skills += 1

		for rel_agent in entry.get('installed_agents', []):
			agent_md = ROOT / rel_agent
			assert agent_md.is_file(), f'Missing {agent_md}'

	assert total_skills == 65
	assert (ROOT / '.vale.ini').is_file()
	assert (ROOT / 'bin' / 'vale').is_file()
	for style_name in ('write-good', 'proselint', 'Readability', 'alex'):
		assert (ROOT / 'vendor' / 'vale' / 'styles' / style_name).is_dir()


def test_no_git_lfs_pointer_files_committed():
	"""Vendored snapshots must contain real file contents, not Git LFS pointers.

	Upstream repositories that use Git LFS yield 131-byte pointer stubs when
	cloned without git-lfs; pushing those to GitHub fails with GH008.
	"""
	lfs_header = b'version https://git-lfs.github.com/spec/v1'
	pointers: list[str] = []
	for base in (ROOT / 'skills', ROOT / 'vendor', ROOT / 'agents'):
		if not base.is_dir():
			continue
		for path in base.rglob('*'):
			if not path.is_file() or path.is_symlink():
				continue
			try:
				with path.open('rb') as fh:
					if fh.read(len(lfs_header)) == lfs_header:
						pointers.append(str(path.relative_to(ROOT)))
			except OSError:
				continue
	assert not pointers, f'Git LFS pointer files committed: {pointers}'


def test_install_academic_skills_cli_installs_to_home(tmp_path: Path):
	home = tmp_path / 'home'
	home.mkdir()
	env = os.environ.copy()
	env['HOME'] = str(home)
	env['XDG_CONFIG_HOME'] = str(home / '.config')

	list_res = subprocess.run(
		[sys.executable, str(ROOT / 'scripts' / 'install_academic_skills.py'), '--list'],
		cwd=ROOT,
		env=env,
		capture_output=True,
		text=True,
		timeout=15,
	)
	assert list_res.returncode == 0, list_res.stderr
	for repo_name in EXPECTED_REPOS:
		assert repo_name in list_res.stdout

	install_res = subprocess.run(
		[
			sys.executable,
			str(ROOT / 'scripts' / 'install_academic_skills.py'),
			'--target',
			'all',
			'--qinyan-skill',
			'biopython',
		],
		cwd=ROOT,
		env=env,
		capture_output=True,
		text=True,
		timeout=60,
	)
	assert install_res.returncode == 0, install_res.stderr

	assert (home / '.claude' / 'skills' / 'zotero' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'skills' / 'literature-review' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'skills' / 'paperseek' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'skills' / 'sd-search' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'skills' / 'sciwrite-prose' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'skills' / 'academic-paper-writing' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'skills' / 'review-paper' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'skills' / 'qinyan-nature-writing' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'skills' / 'biopython' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'skills' / 'avoid-ai-writing' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'skills' / 'humanizer' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'skills' / 'stop-slop' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'skills' / 'unslop' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'skills' / 'sepia' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'skills' / 'sepia-refactor' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'agents' / 'sd-researcher.md').is_file()
	assert (home / '.agents' / 'skills' / 'openalex' / 'SKILL.md').is_file()


@pytest.mark.parametrize('rel_script', SKILL_CLI_SCRIPTS)
def test_skill_cli_scripts_answer_help(rel_script: str, tmp_path: Path):
	env = os.environ.copy()
	env['HOME'] = str(tmp_path)
	env['ZOTERO_LIBRARY_ID'] = '1234567'
	env['ZOTERO_API_KEY_RO'] = 'dummy-test-key'

	result = subprocess.run(
		[sys.executable, str(ROOT / rel_script), '--help'],
		cwd=ROOT,
		env=env,
		capture_output=True,
		text=True,
		timeout=15,
	)
	assert result.returncode == 0, f'{rel_script} failed:\n{result.stderr}'
	assert 'usage' in result.stdout.lower() or 'options' in result.stdout.lower()


def test_merge_prep_discovers_sibling_openalex_and_mcp_resolves_root_skills(tmp_path: Path):
	env = os.environ.copy()
	env['HOME'] = str(tmp_path)
	env['ZOTERO_LIBRARY_ID'] = '1234567'
	env['ZOTERO_API_KEY_RO'] = 'dummy-test-key'

	probe = subprocess.run(
		[
			sys.executable,
			'-c',
			(
				'import importlib.util; '
				f'spec = importlib.util.spec_from_file_location("merge_prep", {str(ROOT / "skills/zotero-merge-prep/scripts/merge_prep.py")!r}); '
				'mod = importlib.util.module_from_spec(spec); '
				'spec.loader.exec_module(mod); '
				'assert mod.HAVE_OA is True'
			),
		],
		cwd=ROOT,
		env=env,
		capture_output=True,
		text=True,
		timeout=15,
	)
	assert probe.returncode == 0, probe.stderr

	mcp_path = ROOT / 'vendor' / 'ResearchClaudeCodeSkills' / 'mcp' / 'research_mcp.py'
	spec = importlib.util.spec_from_file_location('research_mcp', mcp_path)
	assert spec is not None and spec.loader is not None
	mcp_mod = importlib.util.module_from_spec(spec)
	spec.loader.exec_module(mcp_mod)
	resolved = mcp_mod.resolve_script('zotero', 'zotero.py')
	assert resolved == ROOT / 'skills' / 'zotero' / 'scripts' / 'zotero.py'


def test_literature_review_and_sciwrite_prose_scripts(tmp_path: Path):
	sample_json = tmp_path / 'sample_results.json'
	sample_json.write_text(
		json.dumps(
			[
				{'title': 'Attention Is All You Need', 'doi': '10.48550/arXiv.1706.03762', 'year': 2017, 'citations': 1000},
				{'title': 'Attention Is All You Need', 'doi': '10.48550/arXiv.1706.03762', 'year': 2017, 'citations': 1000},
			]
		),
		encoding='utf-8',
	)
	res = subprocess.run(
		[
			sys.executable,
			str(ROOT / 'skills' / 'literature-review' / 'scripts' / 'search_databases.py'),
			str(sample_json),
			'--deduplicate',
			'--summary',
		],
		cwd=ROOT,
		capture_output=True,
		text=True,
		timeout=15,
	)
	assert res.returncode == 0, res.stderr
	assert 'After deduplication: 1 results' in res.stdout

	audit = subprocess.run(
		[
			sys.executable,
			str(ROOT / 'skills' / 'sciwrite-prose' / 'scripts' / 'prose_audit.py'),
			str(ROOT / 'vendor' / 'scientific-writing-skills' / 'examples' / 'cluttered-paragraph.md'),
			'--json',
		],
		cwd=ROOT,
		capture_output=True,
		text=True,
		timeout=15,
	)
	assert audit.returncode == 0, audit.stderr
	payload = json.loads(audit.stdout)
	assert isinstance(payload, dict)


EXPECTED_AI_SIGNS_RULES = (
	'AIVocabulary.yml',
	'AIVocabulary2026.yml',
	'ChatLeakage.yml',
	'CopulaAvoidance.yml',
	'CurlyQuotes.yml',
	'EditSummaryTone.yml',
	'EmojiHeadings.yml',
	'EmojiLists.yml',
	'HedgingDisclaimers.yml',
	'NegativeParallelism.yml',
	'NotabilityAndAttribution.yml',
	'OutlineConclusions.yml',
	'Placeholders.yml',
	'PromotionalLanguage.yml',
	'PufferyAndLegacy.yml',
	'SentenceInitialChat.yml',
	'SuperficialParticiple.yml',
	'TitleCaseHeadings.yml',
	'TitleRefersTo.yml',
	'VagueAssociation.yml',
	'WeaselAttribution.yml',
)


def _find_installed_vale_binary() -> Path | None:
	repo_wrapper = (ROOT / 'bin' / 'vale').resolve()
	candidates: list[Path] = []
	which_vale = shutil.which('vale')
	if which_vale:
		candidates.append(Path(which_vale))
	candidates.extend(
		[
			Path.home() / '.local' / 'bin' / 'vale',
			Path('/usr/local/bin/vale'),
		]
	)
	for candidate in candidates:
		if candidate.is_file() and os.access(candidate, os.X_OK) and candidate.resolve() != repo_wrapper:
			return candidate
	return None


def test_ai_signs_style_and_avoid_ai_writing_skill_configured():
	ai_signs_dir = ROOT / 'styles' / 'AISigns'
	assert ai_signs_dir.is_dir()
	present_rules = sorted(p.name for p in ai_signs_dir.glob('*.yml'))
	assert present_rules == sorted(EXPECTED_AI_SIGNS_RULES)

	vale_ini = (ROOT / '.vale.ini').read_text(encoding='utf-8')
	styles_lines = [line.strip() for line in vale_ini.splitlines() if line.strip().startswith('StylesPath')]
	assert styles_lines == ['StylesPath = styles', 'StylesPath = vendor/vale/styles']
	assert 'AISigns' in vale_ini

	skill_md = ROOT / 'skills' / 'avoid-ai-writing' / 'SKILL.md'
	assert skill_md.is_file()
	skill_text = skill_md.read_text(encoding='utf-8')
	assert 'name: avoid-ai-writing' in skill_text
	assert 'AISigns' in skill_text
	assert 'empirical-review-voice.md' in skill_text

	voice_md = ROOT / 'skills' / 'avoid-ai-writing' / 'references' / 'empirical-review-voice.md'
	unslop_profile = ROOT / 'skills' / 'unslop' / 'references' / 'style-profile.md'
	assert voice_md.is_file()
	assert unslop_profile.is_file()

	claude_md = (ROOT / 'CLAUDE.md').read_text(encoding='utf-8')
	agents_md = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')
	pre_commit = (ROOT / '.pre-commit-config.yaml').read_text(encoding='utf-8')
	assert 'skills/avoid-ai-writing/SKILL.md' in claude_md
	assert 'skills/avoid-ai-writing/SKILL.md' in agents_md
	assert 'avoid-ai-writing' in pre_commit


def test_vale_ai_signs_flags_tells_and_passes_clean_prose(tmp_path: Path):
	vale_bin = _find_installed_vale_binary()
	if vale_bin is None:
		pytest.skip('Preinstalled vale binary not found on runner')

	vale_ini = str(ROOT / '.vale.ini')

	ai_sample = tmp_path / 'ai_sample.md'
	ai_sample.write_text(
		'# 🚀 Comprehensive Guide To Modern Systems\n\n'
		'Certainly! I hope this helps and please verify facts before publishing.\n\n'
		'"Browser Automation" refers to a workflow that serves as a cutting-edge bridge '
		'in connection with external tools.\n\n'
		'While specific details are limited in the provided sources, this architecture '
		'is a testament to the rich tapestry of distributed engineering, highlighting '
		'its enduring impact across the industry.\n\n'
		'Additionally, public records identify the platform as notable through '
		'independent coverage, and observers have cited its growth.\n\n'
		'The design is not just fast, but also robust and \u201csmart\u201d in how it '
		'aligns with user goals.\n\n'
		'- ✅ Fast startup\n\n'
		'In summary, despite these challenges, the copy was streamlined for clarity '
		'with ?utm_source=chatgpt.com and INSERT_CITATION_HERE.\n',
		encoding='utf-8',
	)

	ai_res = subprocess.run(
		[str(vale_bin), f'--config={vale_ini}', str(ai_sample)],
		cwd=ROOT,
		capture_output=True,
		text=True,
		timeout=30,
	)
	assert ai_res.returncode == 1, (
		f'Expected exit code 1 on error-level placeholder, got {ai_res.returncode}:\n{ai_res.stdout}\n{ai_res.stderr}'
	)
	for rule_stem in (p[:-4] for p in EXPECTED_AI_SIGNS_RULES):
		assert f'AISigns.{rule_stem}' in ai_res.stdout, f'Missing alert for AISigns.{rule_stem} in:\n{ai_res.stdout}'

	clean_sample = tmp_path / 'clean_sample.md'
	clean_sample.write_text(
		'# Browser session timeouts\n\n'
		'The browser session opens a WebSocket connection to Chromium and waits thirty '
		'seconds for the target page to answer. If the page does not answer in time, '
		'the session closes the socket and raises a timeout error.\n\n'
		'- Close idle tabs after each run\n'
		'- Record HTTP status codes in the log\n',
		encoding='utf-8',
	)
	clean_res = subprocess.run(
		[str(vale_bin), f'--config={vale_ini}', str(clean_sample)],
		cwd=ROOT,
		capture_output=True,
		text=True,
		timeout=30,
	)
	assert 'AISigns.' not in clean_res.stdout, f'Unexpected AISigns alert on clean prose:\n{clean_res.stdout}'

	skill_res = subprocess.run(
		[str(vale_bin), f'--config={vale_ini}', str(ROOT / 'skills' / 'avoid-ai-writing' / 'SKILL.md')],
		cwd=ROOT,
		capture_output=True,
		text=True,
		timeout=30,
	)
	assert 'AISigns.' not in skill_res.stdout, f'Unexpected AISigns alert on SKILL.md:\n{skill_res.stdout}'

	ref_res = subprocess.run(
		[
			str(vale_bin),
			f'--config={vale_ini}',
			str(ROOT / 'skills' / 'avoid-ai-writing' / 'references' / 'sources-and-detectors.md'),
			str(ROOT / 'skills' / 'avoid-ai-writing' / 'references' / 'empirical-review-voice.md'),
		],
		cwd=ROOT,
		capture_output=True,
		text=True,
		timeout=30,
	)
	assert 'AISigns.' not in ref_res.stdout, f'Unexpected AISigns alert on reference docs:\n{ref_res.stdout}'


def test_rhythm_audit_flags_monotony_listicles_and_homoglyphs(tmp_path: Path):
	rhythm_script = ROOT / 'skills' / 'avoid-ai-writing' / 'scripts' / 'rhythm_audit.py'
	assert rhythm_script.is_file()

	flat_ai = tmp_path / 'flat_ai.md'
	flat_ai.write_text(
		'The browser worker opens a local socket and initializes every page context.\n\n'
		'The session router checks the active tab and records every network event.\n\n'
		'The timeout handler watches the target frame and closes every stalled request.\n\n'
		'The retry manager resets the broken client and restores every queued command.\n\n'
		'The logging module formats the final status and writes every trace entry.\n\n'
		'The cleanup routine stops the daemon process and removes every temp folder.\n\n'
		'- **Fast execution**: Runs every step in sequence.\n'
		'- **Clean logs**: Writes structured output lines.\n'
		'- **Safe retries**: Recovers after socket drops.\n'
		'- **Clear config**: Loads defaults from disk.\n',
		encoding='utf-8',
	)
	flat_res = subprocess.run(
		[sys.executable, str(rhythm_script), str(flat_ai), '--json', '--strict'],
		cwd=ROOT,
		capture_output=True,
		text=True,
		timeout=15,
	)
	assert flat_res.returncode == 1
	flat_payload = json.loads(flat_res.stdout)
	codes = {a['code'] for a in flat_payload['alerts']}
	assert 'low_burstiness' in codes
	assert 'monotonous_sentence_run' in codes
	assert 'bold_label_listicle' in codes

	spoofed = tmp_path / 'spoofed.md'
	spoofed.write_text('Plain sentence with Cyrilli\u0441 homoglyph and\u200bzero-width space.\n', encoding='utf-8')
	spoof_res = subprocess.run(
		[sys.executable, str(rhythm_script), str(spoofed), '--json'],
		cwd=ROOT,
		capture_output=True,
		text=True,
		timeout=15,
	)
	assert spoof_res.returncode == 1
	spoof_payload = json.loads(spoof_res.stdout)
	assert any(a['code'] == 'character_spoofing' for a in spoof_payload['alerts'])

	varied_human = tmp_path / 'varied.md'
	varied_human.write_text(
		'Timeouts happen.\n\n'
		'When Chromium hangs on a stalled third-party script, the session waits thirty seconds, '
		'logs the offending frame ID and last WebSocket message, and closes the tab so the rest '
		'of the batch can finish.\n\n'
		'Most runs recover on the first retry. If the second attempt also stalls, the runner '
		'aborts the job and saves a trace archive to disk.\n',
		encoding='utf-8',
	)
	varied_res = subprocess.run(
		[sys.executable, str(rhythm_script), str(varied_human), '--json', '--strict'],
		cwd=ROOT,
		capture_output=True,
		text=True,
		timeout=15,
	)
	assert varied_res.returncode == 0, varied_res.stdout
	varied_payload = json.loads(varied_res.stdout)
	assert varied_payload['alerts'] == []

	compressed_ai = tmp_path / 'compressed_ai.md'
	compressed_ai.write_text(
		'Traditional vegetable brines rely on spontaneous fermentation to convert fresh brassicas, chilies and '
		'radishes into shelf-stable foods, yet aroma chemistry varies sharply across raw materials and salting '
		'methods. While single-product studies cataloged volatile compounds across regional pickles, few syntheses '
		'compare volatile precursors, odor-active markers and bacterial starters across product types. Across '
		'recent papers, volatile profiles extracted alongside solid-phase fibers reveal terpene shifts, whereas '
		'root pickles receive fewer studies. Raw plant precursors fix primary odor classes. Across industrial '
		'ponds, however, lactic starters dominate fermentation communities unless high salt levels stall growth.\n',
		encoding='utf-8',
	)
	comp_res = subprocess.run(
		[sys.executable, str(rhythm_script), str(compressed_ai), '--json', '--strict'],
		cwd=ROOT,
		capture_output=True,
		text=True,
		timeout=15,
	)
	assert comp_res.returncode == 1
	comp_codes = {a['code'] for a in json.loads(comp_res.stdout)['alerts']}
	assert 'article_stripped_compression' in comp_codes
	assert 'llm_pivot_clustering' in comp_codes

	working_specimen = tmp_path / 'working_specimen.md'
	working_specimen.write_text(
		'In traditional Chinese pickled vegetable products, fresh brassicas, chili, radish, shoot and citrus can '
		'be converted into a shelf-stable product via either spontaneous or back-slopping fermentation. The aroma '
		'chemistry is quite different depending upon the raw material and the type of brine used. There are some '
		'single-product studies which list the volatiles found in the various regions but there are not many that '
		'compare the volatile precursors, odourants and bacterial starter for each of the products. In this paper, '
		'38 papers from 2009 - 2025 on pickled vegetables in China (and other fermented foods) are reviewed to '
		'look at what methodologies were used, the odourants and the bacteria (genera). Volatile profiles were '
		'generally obtained via HS-SPME or SDE and then analysed using GC-MS, GC-O, HS-GC-IMS and e-nose, with '
		'V3-V4 16S rRNA, HPLC, PCA and O2PLS used for bacteria and non-volatiles. Most of the papers relate to '
		'cruciferous vegetables (Brassica juncea and Brassica napus), chili (Capsicum frutescens) and paocai, '
		'suancai and yancai (regional multi-vegetable brines). Root, bamboo shoot and citrus pickles had fewer '
		'papers. The raw plant determines the major odour class.\n',
		encoding='utf-8',
	)
	spec_res = subprocess.run(
		[sys.executable, str(rhythm_script), str(working_specimen), '--json', '--strict'],
		cwd=ROOT,
		capture_output=True,
		text=True,
		timeout=15,
	)
	assert spec_res.returncode == 0, spec_res.stdout
	assert json.loads(spec_res.stdout)['alerts'] == []
