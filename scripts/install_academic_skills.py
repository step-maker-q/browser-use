from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / 'vendor' / 'MANIFEST.json'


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


def _collect_skill_paths(manifest: dict[str, Any]) -> list[Path]:
	skills: list[Path] = []
	for repo in manifest['repositories']:
		for rel_skill in repo.get('installed_skills', []):
			skill_dir = ROOT / rel_skill
			assert (skill_dir / 'SKILL.md').is_file(), f'Missing SKILL.md in {skill_dir}'
			skills.append(skill_dir)
	assert skills, 'No academic skills discovered in manifest'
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
) -> list[Path]:
	manifest = load_manifest(manifest_path)
	skill_sources = _collect_skill_paths(manifest)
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
	parser = argparse.ArgumentParser(description='Install bundled academic research skills and repositories.')
	parser.add_argument(
		'--target',
		choices=sorted([*TARGET_SKILL_DIRS, 'all']),
		default='claude',
		help='Target assistant skill directory (default: claude). Use "project" for .claude/ in this repo.',
	)
	parser.add_argument('--path', type=Path, help='Custom output skills directory.')
	parser.add_argument('--list', action='store_true', help='List bundled repositories, skills, and agents.')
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

	install_skills_and_agents(target=args.target, custom_path=args.path)

	if args.install_paperseek:
		return install_paperseek_runtime(venv_dir=args.paperseek_venv)

	return 0


if __name__ == '__main__':
	raise SystemExit(main())
