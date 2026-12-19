import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / 'release'
RELEASE.mkdir(exist_ok=True)

EXCLUDE_DIRS = {'__pycache__', 'build', 'dist', 'release', '.git', '.pytest_cache', '.venv', 'venv'}
EXCLUDE_SUFFIXES = {'.pyc', '.pyo'}


def add_source():
    target = RELEASE / '数智求职匹配工作台-源码.zip'
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as zf:
        for path in ROOT.rglob('*'):
            if not path.is_file():
                continue
            rel = path.relative_to(ROOT)
            if any(part in EXCLUDE_DIRS for part in rel.parts):
                continue
            if path.suffix.lower() in EXCLUDE_SUFFIXES:
                continue
            zf.write(path, Path('job-match-workbench') / rel)
    return target


def add_windows_build():
    dist_dir = ROOT / 'dist' / '数智求职匹配工作台'
    if not dist_dir.exists():
        return None
    target = RELEASE / '数智求职匹配工作台-Windows程序.zip'
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as zf:
        for path in dist_dir.rglob('*'):
            if path.is_file():
                rel = path.relative_to(dist_dir.parent)
                zf.write(path, Path('数智求职匹配工作台') / rel)
    return target


if __name__ == '__main__':
    print(add_source())
    exe_zip = add_windows_build()
    if exe_zip:
        print(exe_zip)
