import os
import json
import shutil
import time
from pathlib import Path
from evals.cases import CASES
from evals.checks import check_result

ROOT = Path(__file__).resolve().parent.parent

SOURCE_DB = ROOT / "data" / "shop.db"
TEST_DB = ROOT / "data" / "shop_test.db"

os.environ["DB_PATH"] = str(TEST_DB)

from src.agent import run_agent
from evals.cases import CASES

RESULTS_PATH = ROOT / "results" / "eval_results_repeated.json"
def run_eval():
    REPEATS = 3
    if RESULTS_PATH.exists():
        with open(RESULTS_PATH, encoding="utf-8") as file:
            results = json.load(file)

        results = [r for r in results if "error" not in r]
    else:
        results = []

    completed = {
        (r["id"], r.get("repeat", 1))
        for r in results
    }

    print(f"Уже выполнено тестов: {len(results)}")

    for i, case in enumerate(CASES * REPEATS):
        repeat = i // len(CASES) + 1
        if (case["id"], repeat) in completed:
            continue
        shutil.copyfile(SOURCE_DB, TEST_DB)

        print(f"\nТест {case['id']}: {case['task']}")

        start = time.perf_counter()

        try:
            result = run_agent(
                case["task"],
                email=case.get("email"),
                verbose=False
            )
            passed = check_result(
                case, result, SOURCE_DB, TEST_DB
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
                "trace": result["trace"],
                "repeat": repeat,
                "passed": passed
            }

        except Exception as error:
            record = {
                "id": case["id"],
                "error": str(error)
            }

        results.append(record)

        print(record.get("answer", record.get("error")))

        with open(
            RESULTS_PATH,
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
    passed_count = sum(
        r.get("passed") is True for r in results
    )

    success_rate = passed_count / len(results) * 100

    print(f"Успешных тестов: {passed_count}")
    print(f"Success Rate: {success_rate:.2f}%")


if __name__ == "__main__":
    run_eval()