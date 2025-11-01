import openai
from openai import OpenAI
import os
from pathlib import Path
from dotenv import load_dotenv
import getpass

# Ensure local .env is loaded so OPENAI creds are available.
_BASE_DIR = Path(__file__).resolve().parent
_ENV_PATH = _BASE_DIR / ".env"


def _collect_env_data(env_path):
    values = {}
    if env_path.exists():
        with env_path.open("r") as env_file:
            for line in env_file:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip()
    return values


def _prompt_for_env_value(key, default=""):
    prompt_text = f"Enter value for {key}"
    prompt_text = f"{prompt_text} [{default}]: " if default else f"{prompt_text}: "

    while True:
        if "KEY" in key.upper() or "PASS" in key.upper():
            value = getpass.getpass(prompt_text).strip()
        else:
            value = input(prompt_text).strip()

        if value:
            return value
        if default:
            return default
        print("Value cannot be empty.")


def _write_env_file(env_path, values):
    env_path.parent.mkdir(parents=True, exist_ok=True)
    with env_path.open("w") as env_file:
        for key, value in values.items():
            env_file.write(f"{key}={value}\n")
    print(f".env file stored at {env_path}.")


def _ensure_openai_key():
    env_values = _collect_env_data(_ENV_PATH) if _ENV_PATH.exists() else {}
    updated = False

    if not _ENV_PATH.exists():
        print(f".env file not found at {_ENV_PATH}. Creating a new one.")
        updated = True

    openai_key = env_values.get("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("API_KEY")
    if not openai_key:
        openai_key = _prompt_for_env_value("OPENAI_API_KEY")
        updated = True

    if env_values.get("OPENAI_API_KEY") != openai_key:
        env_values["OPENAI_API_KEY"] = openai_key
        updated = True

    if not env_values.get("API_KEY"):
        env_values["API_KEY"] = openai_key
        updated = True

    if updated:
        _write_env_file(_ENV_PATH, env_values)

    load_dotenv(dotenv_path=_ENV_PATH, override=True)
    os.environ.setdefault("OPENAI_API_KEY", openai_key)
    os.environ.setdefault("API_KEY", openai_key)
    return openai_key


_CACHED_OPENAI_KEY = _ensure_openai_key()


def _resolve_api_key():
    return _CACHED_OPENAI_KEY

def ai_process(Umodel, Intstruction, Prompt):
    if Umodel == "turbo":
        model = "gpt-5-nano-2025-08-07"
    if Umodel == "middle":
        model = "gpt-5-mini-2025-08-07"
    if Umodel == "deep":
        model = "gpt-5-2025-08-07"
    # openai.api_key = ai_management.API_key
    client = OpenAI(api_key=_resolve_api_key())  # ключ он сам найдёт через переменную окружения OPENAI_API_KEY
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": str(Intstruction)},
            {"role": "user", "content": str(Prompt)},
        ]
    )
    return response.choices[0].message.content

class AI():
    def __init__(self):
        self.API_key = _resolve_api_key()
    def ai_process(self, Umodel, Intstruction, Prompt):
        if Umodel == "turbo":
            model = "gpt-5-nano-2025-08-07"
        if Umodel == "middle":
            model = "gpt-5-mini-2025-08-07"
        if Umodel == "deep":
            model = "gpt-5-2025-08-07"
        # openai.api_key = ai_management.API_key
        client = OpenAI(api_key=self.API_key)  # ключ он сам найдёт через переменную окружения OPENAI_API_KEY
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": str(Intstruction)},
                {"role": "user", "content": str(Prompt)},
            ]
        )
        return response.choices[0].message.content
    
ai_management = AI()
