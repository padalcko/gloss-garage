#!/usr/bin/env python3
"""Refresh cases, sitemap and AI knowledge in order; no publishing or dependencies."""
from pathlib import Path
import shutil
import subprocess,sys
root=Path(__file__).resolve().parents[1]
for script in ('build-cases.py','build-contact.py','build-public.py','build-privacy.py','build-ai-search.py','check-ai-search.py'):
    command = [sys.executable, str(root/'scripts'/script)]
    if script == 'check-ai-search.py':
        command.append('--no-report')
    subprocess.run(command, cwd=root, check=True)

# Keep the deployable static output synchronized as the final stage of the
# standard production build. Generated Markdown remains available in dist.
dist=root/'dist'
excluded={'dist','scripts','docs','.git','.codex','.agents','node_modules','__pycache__'}
for source in root.iterdir():
    if source.name in excluded or source.name in {'AGENTS.md','README.md','DESIGN_SYSTEM.md','.gitignore'}:
        continue
    target=dist/source.name
    if source.is_dir():
        shutil.copytree(source,target,dirs_exist_ok=True,ignore=shutil.ignore_patterns('.DS_Store','__pycache__'))
    elif source.is_file():
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(source,target)
print('Synchronized production output to dist/')
