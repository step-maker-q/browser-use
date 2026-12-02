from __future__ import annotations

import importlib.util
import json
import os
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

	assert total_skills == 56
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
