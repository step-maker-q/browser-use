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

	assert total_skills == 17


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
		[sys.executable, str(ROOT / 'scripts' / 'install_academic_skills.py'), '--target', 'all'],
		cwd=ROOT,
		env=env,
		capture_output=True,
		text=True,
		timeout=30,
	)
	assert install_res.returncode == 0, install_res.stderr

	assert (home / '.claude' / 'skills' / 'zotero' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'skills' / 'literature-review' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'skills' / 'paperseek' / 'SKILL.md').is_file()
	assert (home / '.claude' / 'skills' / 'sd-search' / 'SKILL.md').is_file()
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


def test_literature_review_search_databases_script(tmp_path: Path):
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
