# src/core/logger.py
from pathlib import Path
import os
import logging
import logging.handlers
import tempfile

def get_log_dir():
    local_appdata = os.getenv('LOCALAPPDATA')
    if local_appdata:
        preferred = Path(local_appdata) / "AuroraTexture" / "logs"
    else:
        preferred = Path.home() / "AppData" / "Local" / "AuroraTexture" / "logs"

    try:
        preferred.mkdir(parents=True, exist_ok=True)
        return preferred
    except Exception:
        try:
            fallback = Path.cwd() / "logs"
            fallback.mkdir(parents=True, exist_ok=True)
            return fallback
        except Exception:
            tmp = Path(tempfile.gettempdir()) / "AuroraTexture_logs"
            tmp.mkdir(parents=True, exist_ok=True)
            return tmp

LOG_DIR = get_log_dir()
LOG_FILE = LOG_DIR / "aurora.log"

logger = logging.getLogger("auroratexture")
logger.setLevel(logging.DEBUG)

handler = logging.handlers.RotatingFileHandler(
    filename=str(LOG_FILE),
    maxBytes=5 * 1024 * 1024,
    backupCount=3,
    encoding="utf-8"
)
formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)

if os.getenv("AURORA_DEBUG", "") == "1":
    console = logging.StreamHandler()
    console.setFormatter(formatter)
    logger.addHandler(console)