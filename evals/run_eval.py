import os
import json
import shutil
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SOURCE_DB = ROOT / "data" / "shop.db"
TEST_DB = ROOT / "data" / "shop_test.db"

os.environ["DB_PATH"] = str(TEST_DB)

from src.agent import run_agent
from evals.cases import CASES


def run_eval():
    results = []

    for case in CASES:
        shutil.copyfile(SOURCE_DB, TEST_DB)

        print(f"\nТест {case['id']}: {case['task']}")

        start = time.perf_counter()

        try:
            result = run_agent(
                case["task"],
                email=case.get("email"),
                verbose=False
            )

            record = {
                "id": case["id"],
                "category": case["category"],
                "task": case["task"],
                "expected": case["expected"],
                "answer": result["answer"],
                "steps": result["steps"],
                "tokens": result["tokens"],
                "time": round(time.perf_counter() - start, 2),
                "trace": result["trace"]
            }

        except Exception as error:
            record = {
                "id": case["id"],
                "error": str(error)
            }

        results.append(record)

        print(record.get("answer", record.get("error")))

        with open(
            ROOT / "results" / "eval_results.json",
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                results, file,
                ensure_ascii=False, indent=2
            )

        if "rate_limit_exceeded" in record.get("error", ""):
            print("Достигнут лимит API. Тестирование остановлено.")
            break

        time.sleep(20)

    print(f"\nВыполнено тестов: {len(results)}")


if __name__ == "__main__":
    run_eval()