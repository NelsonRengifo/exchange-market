from dotenv import load_dotenv
from pathlib import Path


def load_environment() -> None:

    ENV_PATH = _get_root() / ".env"
    load_dotenv(ENV_PATH, override=True)

def _get_root() -> str:

    current = Path(__file__).resolve()
    
    while True:

        if (current / ".env").exists():
            return current

        current = current.parent



