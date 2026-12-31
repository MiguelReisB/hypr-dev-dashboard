# Imports
import json
import os
import logging
import tempfile
from datetime import datetime
from pathlib import Path
from logging.handlers import RotatingFileHandler

# Path to the cache directory for the developer widget
CACHE_DIR = Path(
    os.environ.get("XDG_CACHE_HOME")
    or Path.home() / ".cache"
) / "developer-widget"

CACHE_VERSION = 1

# Configures logging for the developer widget, creating a rotating file handler for the log file in the cache directory
def configure_logging():

    try:
        CACHE_DIR.mkdir(
            parents=True,
            exist_ok=True,
            mode=0o700
        )

        handler = RotatingFileHandler(
            CACHE_DIR / "widget.log",
            maxBytes=256 * 1024,
            backupCount=1,
            encoding="utf-8"
        )

        logging.basicConfig(
            level=logging.WARNING,
            format="%(asctime)s - %(levelname)s - %(message)s",
            handlers=[handler]
        )

    except OSError:
        logging.basicConfig(
            level=logging.WARNING
        )

# Saves the given data to a cache file with the specified name, including a version number and timestamp
def save_cache(name: str, data: dict) -> None:

    temporary_path = None

    payload = {
        "version": CACHE_VERSION,
        "saved_at": datetime.now().astimezone().isoformat(),
        "data": data
    }

    try:
        CACHE_DIR.mkdir(
            parents=True,
            exist_ok=True,
            mode=0o700
        )

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=CACHE_DIR,
            delete=False
        ) as temporary:

            temporary_path = Path(temporary.name)

            json.dump(
                payload,
                temporary,
                ensure_ascii=False,
                indent=2
            )

        os.replace(
            temporary_path,
            CACHE_DIR / f"{name}.json"
        )

    except OSError:
        logging.exception(
            "Failed to save cache: %s",
            name
        )

    finally:

        if temporary_path is not None:

            try:
                temporary_path.unlink(missing_ok=True)

            except OSError:
                logging.warning(
                    "Failed to remove temporary cache file"
                )

# Loads the cache data from a file with the specified name, returning the data as a dictionary if successful, or None if the file does not exist or an error occurs
def load_cache(name: str) -> dict | None:

    path = CACHE_DIR / f"{name}.json"

    try:

        with path.open("r", encoding="utf-8") as file:
            payload = json.load(file)

        if payload["version"] != CACHE_VERSION:
            raise ValueError("Unsupported cache version")

        datetime.fromisoformat(payload["saved_at"])

        data = payload["data"]

        if not isinstance(data, dict):
            raise ValueError("Invalid cache data")

        return data

    except FileNotFoundError:
        return None

    except (OSError, ValueError, KeyError, TypeError):

        logging.exception(
            "Failed to load cache: %s",
            name
        )

        return None