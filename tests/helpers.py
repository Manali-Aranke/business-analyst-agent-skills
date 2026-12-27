"""Shared by the tests: loads a skill's script and points at the test cases."""
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "evals"


def load(skill, name):
    path = ROOT / "skills" / skill / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(skill, name, *args):
    path = ROOT / "skills" / skill / "scripts" / f"{name}.py"
    r = subprocess.run([sys.executable, str(path), *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def example(skill, file):
    """The JSON example printed in a skill's reference page. Testing it keeps the page correct."""
    text = (ROOT / "skills" / skill / "references" / file).read_text(encoding="utf-8")
    return json.loads(re.search(r"```json\n(.*?)```", text, re.S).group(1))
