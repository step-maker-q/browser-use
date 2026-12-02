from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / 'vendor' / 'MANIFEST.json'
QINYAN_SKILLS_ROOT = ROOT / 'vendor' / 'qinyan-academic-skills' / 'skills'

VALE_NPM_PACKAGES = {
	('linux', 'x86_64'): '@taskless/vale-linux-x64',
	('linux', 'amd64'): '@taskless/vale-linux-x64',
	('linux', 'aarch64'): '@taskless/vale-linux-arm64',
	('linux', 'arm64'): '@taskless/vale-linux-arm64',
	('darwin', 'arm64'): '@taskless/vale-darwin-arm64',
	('darwin', 'aarch64'): '@taskless/vale-darwin-arm64',
	('darwin', 'x86_64'): '@taskless/vale-darwin-x64',
	('windows', 'amd64'): '@taskless/vale-win32-x64',
	('windows', 'x86_64'): '@taskless/vale-win32-x64',
	('windows', 'arm64'): '@taskless/vale-win32-arm64',
}


def _xdg_config_home() -> Path:
	config_home = os.environ.get('XDG_CONFIG_HOME')
	if config_home:
		return Path(config_home).expanduser()
	return Path.home() / '.config'


TARGET_SKILL_DIRS = {
	'agents': lambda: Path.home() / '.agents' / 'skills',
	'claude': lambda: Path.home() / '.claude' / 'skills',
	'codex': lambda: Path.home() / '.codex' / 'skills',
	'copilot': lambda: Path.home() / '.copilot' / 'skills',
	'cursor': lambda: Path.home() / '.cursor' / 'skills',
	'gemini': lambda: Path.home() / '.gemini' / 'skills',
	'openclaw': lambda: Path.home() / '.openclaw' / 'skills',
	'opencode': lambda: _xdg_config_home() / 'opencode' / 'skills',
	'project': lambda: ROOT / '.claude' / 'skills',
}


def _log_info(message: str) -> None:
	print(message)


def _log_error(message: str) -> None:
	print(f'Error: {message}', file=sys.stderr)


def load_manifest(manifest_path: Path = MANIFEST_PATH) -> dict[str, Any]:
	assert manifest_path.is_file(), f'Manifest file not found: {manifest_path}'
	data = json.loads(manifest_path.read_text(encoding='utf-8'))
	assert isinstance(data, dict) and 'repositories' in data, 'Invalid manifest structure'
	return data


def _collect_skill_paths(
	manifest: dict[str, Any],
	qinyan_all: bool = False,
	qinyan_category: str | None = None,
	qinyan_skill: str | None = None,
) -> list[Path]:
	skills_by_name: dict[str, Path] = {}
	for repo in manifest['repositories']:
		for rel_skill in repo.get('installed_skills', []):
			skill_dir = ROOT / rel_skill
			assert (skill_dir / 'SKILL.md').is_file(), f'Missing SKILL.md in {skill_dir}'
			skills_by_name[skill_dir.name] = skill_dir

	local_writing_skill = ROOT / 'skills' / 'avoid-ai-writing'
	if (local_writing_skill / 'SKILL.md').is_file():
		skills_by_name[local_writing_skill.name] = local_writing_skill

	if (qinyan_all or qinyan_category or qinyan_skill) and QINYAN_SKILLS_ROOT.is_dir():
		for cat_dir in sorted(p for p in QINYAN_SKILLS_ROOT.iterdir() if p.is_dir()):
			if qinyan_category and not cat_dir.name.startswith(qinyan_category) and qinyan_category not in cat_dir.name:
				continue
			for s_dir in sorted(p for p in cat_dir.iterdir() if p.is_dir() and (p / 'SKILL.md').is_file()):
				if qinyan_skill and s_dir.name != qinyan_skill:
					continue
				if s_dir.name not in skills_by_name:
					skills_by_name[s_dir.name] = s_dir

	skills = list(skills_by_name.values())
	assert skills, 'No academic skills discovered'
	return skills


def _collect_agent_paths(manifest: dict[str, Any]) -> list[Path]:
	agents: list[Path] = []
	for repo in manifest['repositories']:
		for rel_agent in repo.get('installed_agents', []):
			agent_file = ROOT / rel_agent
			assert agent_file.is_file(), f'Missing agent file: {agent_file}'
			agents.append(agent_file)
	return agents


def _resolve_skill_roots(target: str, custom_path: Path | None) -> list[Path]:
	if custom_path is not None:
		return [custom_path.expanduser()]
	if target == 'all':
		return [builder() for name, builder in TARGET_SKILL_DIRS.items() if name != 'project']
	return [TARGET_SKILL_DIRS[target]()]


def _resolve_agent_roots(target: str, custom_path: Path | None) -> list[Path]:
	if custom_path is not None:
		return [custom_path.expanduser().parent / 'agents']
	if target == 'project':
		return [ROOT / '.claude' / 'agents']
	if target in ('claude', 'all'):
		return [Path.home() / '.claude' / 'agents']
	return []


def install_skills_and_agents(
	target: str = 'claude',
	custom_path: Path | None = None,
	manifest_path: Path = MANIFEST_PATH,
	qinyan_all: bool = False,
	qinyan_category: str | None = None,
	qinyan_skill: str | None = None,
) -> list[Path]:
	manifest = load_manifest(manifest_path)
	skill_sources = _collect_skill_paths(
		manifest,
		qinyan_all=qinyan_all,
		qinyan_category=qinyan_category,
		qinyan_skill=qinyan_skill,
	)
	agent_sources = _collect_agent_paths(manifest)
	installed_paths: list[Path] = []

	for skills_root in _resolve_skill_roots(target, custom_path):
		skills_root.mkdir(parents=True, exist_ok=True)
		for src_dir in skill_sources:
			dest_dir = skills_root / src_dir.name
			if dest_dir.exists():
				shutil.rmtree(dest_dir)
			shutil.copytree(src_dir, dest_dir)
			installed_paths.append(dest_dir)
			_log_info(f'Installed skill {src_dir.name} -> {dest_dir}')

	for agents_root in _resolve_agent_roots(target, custom_path):
		agents_root.mkdir(parents=True, exist_ok=True)
		for src_file in agent_sources:
			dest_file = agents_root / src_file.name
			shutil.copy2(src_file, dest_file)
			installed_paths.append(dest_file)
			_log_info(f'Installed agent {src_file.name} -> {dest_file}')

	assert installed_paths, 'Expected at least one installed path'
	return installed_paths


def install_vale_runtime(dest_dir: Path | None = None) -> int:
	sys_name = platform.system().lower()
	arch = platform.machine().lower()
	pkg_name = VALE_NPM_PACKAGES.get((sys_name, arch))
	if pkg_name is None:
		_log_error(f'Unsupported OS/architecture for prebuilt Vale package: {sys_name}/{arch}')
		return 1

	exe_name = 'vale.exe' if sys_name == 'windows' else 'vale'
	target_dir = (dest_dir or (Path.home() / '.local' / 'bin')).expanduser()
	target_dir.mkdir(parents=True, exist_ok=True)
	target_bin = target_dir / exe_name

	encoded_pkg = urllib.parse.quote(pkg_name, safe='@')
	meta_url = f'https://registry.npmjs.org/{encoded_pkg}'
	with urllib.request.urlopen(meta_url, timeout=30) as resp:
		meta = json.load(resp)

	versions = sorted(meta.get('versions', {}).keys())
	if not versions:
		_log_error(f'No published versions found for {pkg_name}')
		return 1

	tarball_url = meta['versions'][versions[-1]]['dist']['tarball']
	with tempfile.TemporaryDirectory() as tmp:
		tmp_path = Path(tmp)
		tgz_file = tmp_path / 'vale.tgz'
		with urllib.request.urlopen(tarball_url, timeout=60) as resp:
			tgz_file.write_bytes(resp.read())

		with tarfile.open(tgz_file, 'r:gz') as tf:
			member_name = f'package/{exe_name}'
			extracted = tf.extractfile(member_name)
			if extracted is None:
				_log_error(f'Binary {member_name} missing in archive {tarball_url}')
				return 1
			target_bin.write_bytes(extracted.read())

	mode = target_bin.stat().st_mode
	target_bin.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
	_log_info(f'Installed Vale ({versions[-1]}) -> {target_bin}')

	if dest_dir is None and sys_name != 'windows':
		usr_local_bin = Path('/usr/local/bin/vale')
		if usr_local_bin.parent.is_dir() and os.access(usr_local_bin.parent, os.W_OK):
			shutil.copy2(target_bin, usr_local_bin)
			usr_local_bin.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
			_log_info(f'Installed Vale system binary -> {usr_local_bin}')

	return 0


def _find_python_312() -> str | None:
	for candidate in ('python3.13', 'python3.12', sys.executable, 'python3'):
		exe = shutil.which(candidate) if not Path(candidate).is_file() else candidate
		if not exe:
			continue
		probe = subprocess.run(
			[exe, '-c', 'import sys; raise SystemExit(0 if sys.version_info >= (3, 12) else 1)'],
			capture_output=True,
			text=True,
		)
		if probe.returncode == 0:
			return exe
	return None


def install_paperseek_runtime(venv_dir: Path | None = None) -> int:
	python_exe = _find_python_312()
	if python_exe is None:
		_log_error('PaperSeek Community requires Python 3.12+. Install Python 3.12+ and rerun with --install-paperseek.')
		return 1

	target_venv = (venv_dir or (Path.home() / '.local' / 'share' / 'paperseek' / 'venv')).expanduser()
	backend_dir = ROOT / 'vendor' / 'paperseek' / 'backend'
	mcp_dir = ROOT / 'vendor' / 'paperseek' / 'integrations' / 'mcp'
	assert backend_dir.is_dir() and mcp_dir.is_dir(), 'Bundled PaperSeek directories are missing under vendor/paperseek'

	if not target_venv.exists():
		subprocess.run([python_exe, '-m', 'venv', str(target_venv)], check=True)

	venv_python = target_venv / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
	subprocess.run([str(venv_python), '-m', 'pip', 'install', str(backend_dir), str(mcp_dir)], check=True)
	_log_info(f'Installed PaperSeek + paperseek-mcp into {target_venv}')
	return 0


def _print_catalog(manifest: dict[str, Any]) -> None:
	for repo in manifest['repositories']:
		_log_info(f'{repo["name"]} ({repo["upstream_url"]} @ {repo["commit"][:10]}) -> {repo["vendor_path"]}')
		for skill in repo.get('installed_skills', []):
			_log_info(f'  skill: {skill}')
		for agent in repo.get('installed_agents', []):
			_log_info(f'  agent: {agent}')


def _build_parser() -> argparse.ArgumentParser:
	parser = argparse.ArgumentParser(description='Install bundled academic research skills, repositories, and Vale.')
	parser.add_argument(
		'--target',
		choices=sorted([*TARGET_SKILL_DIRS, 'all']),
		default='claude',
		help='Target assistant skill directory (default: claude). Use "project" for .claude/ in this repo.',
	)
	parser.add_argument('--path', type=Path, help='Custom output skills directory.')
	parser.add_argument('--list', action='store_true', help='List bundled repositories, skills, and agents.')
	parser.add_argument(
		'--qinyan-all', action='store_true', help='Also install all 187 domain skills from qinyan-academic-skills.'
	)
	parser.add_argument('--qinyan-category', help='Also install Qinyan skills matching a category prefix/name (e.g. "05").')
	parser.add_argument('--qinyan-skill', help='Also install a specific named skill from qinyan-academic-skills.')
	parser.add_argument('--install-vale', action='store_true', help='Install the Vale prose linter binary.')
	parser.add_argument('--vale-only', action='store_true', help='Only install Vale without copying skills.')
	parser.add_argument('--vale-dest', type=Path, help='Custom directory for the Vale binary.')
	parser.add_argument(
		'--install-paperseek',
		action='store_true',
		help='Install bundled PaperSeek Community + paperseek-mcp into an isolated Python 3.12+ venv.',
	)
	parser.add_argument('--paperseek-venv', type=Path, help='Custom virtual environment path for --install-paperseek.')
	return parser


def main(argv: list[str] | None = None) -> int:
	args = _build_parser().parse_args(argv)
	manifest = load_manifest()

	if args.list:
		_print_catalog(manifest)
		return 0

	if not args.vale_only:
		install_skills_and_agents(
			target=args.target,
			custom_path=args.path,
			qinyan_all=args.qinyan_all,
			qinyan_category=args.qinyan_category,
			qinyan_skill=args.qinyan_skill,
		)

	if args.install_vale or args.vale_only:
		rc = install_vale_runtime(dest_dir=args.vale_dest)
		if rc != 0:
			return rc

	if args.install_paperseek:
		return install_paperseek_runtime(venv_dir=args.paperseek_venv)

	return 0


if __name__ == '__main__':
	raise SystemExit(main())
