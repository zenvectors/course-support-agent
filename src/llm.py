
import json
import os
import subprocess
import time


BASE_URL = os.environ["LLM_BASE_URL"]
API_KEY = os.environ["LLM_API_KEY"]
MODEL = os.environ["LLM_MODEL"]


def chat(messages, tools=None, **params):
    body = {
        "model": MODEL,
        "messages": messages,
        **params
    }

    if tools:
        body["tools"] = tools

    time.sleep(15)
    
    result = subprocess.run(
        [
            "curl.exe",
            "--silent",
            "--show-error",
            "--max-time", "120",
            f"{BASE_URL}/chat/completions",
            "-H", "Content-Type: application/json",
            "--config", "-",
            "-d", json.dumps(body)
        ],
        input=f'header = "Authorization: Bearer {API_KEY}"\n',
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True
    )

    response = json.loads(result.stdout)

    if "error" in response:
        raise RuntimeError(response["error"])

    
    # if "error" in response:
    #     if response["error"].get("code") == "rate_limit_exceeded":
    #         print("Лимит API. Ожидаем 65 секунд...")
    #         time.sleep(65)
    #         return chat(messages, tools=tools, **params)

    #     raise RuntimeError(response["error"])

    return response
