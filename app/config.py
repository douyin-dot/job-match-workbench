import json
import os
from pathlib import Path

APP_NAME = 'JobMatchWorkbench'
DATA_DIR = Path(os.environ.get('APPDATA', str(Path.home()))) / APP_NAME
DB_PATH = DATA_DIR / 'workbench.db'
CONFIG_PATH = DATA_DIR / 'config.json'

DEFAULT_CONFIG = {
    'base_url': 'https://api.deepseek.com/v1',
    'api_key': '',
    'model': 'deepseek-chat',
    'timeout': 45,
}


def ensure_data_dir():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return DATA_DIR


def load_config():
    ensure_data_dir()
    if not CONFIG_PATH.exists():
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding='utf-8'))
    except (json.JSONDecodeError, OSError):
        return DEFAULT_CONFIG.copy()
    merged = DEFAULT_CONFIG.copy()
    merged.update({k: v for k, v in data.items() if k in DEFAULT_CONFIG})
    return merged


def save_config(config):
    ensure_data_dir()
    CONFIG_PATH.write_text(
        json.dumps(config, ensure_ascii=False, indent=2),
        encoding='utf-8',
    )
