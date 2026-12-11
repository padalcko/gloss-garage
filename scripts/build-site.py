#!/usr/bin/env python3
"""Refresh cases, sitemap and AI knowledge in order; no publishing or dependencies."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[1]
for script in ('build-cases.py','build-contact.py','build-public.py','build-privacy.py','build-ai-search.py','check-ai-search.py'):
    command = [sys.executable, str(root/'scripts'/script)]
    if script == 'check-ai-search.py':
        command.append('--no-report')
    subprocess.run(command, cwd=root, check=True)
