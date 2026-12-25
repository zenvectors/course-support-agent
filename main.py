import re
from src.agent import run_agent


def main():
    print("Агент поддержки онлайн-школы")
    print("Для выхода напишите exit\n")

    history = []
    email = None

    while True:
        task = input("Вы: ").strip()

        if task.lower() == "exit":
            break

        if not task:
            continue
        
        match = re.search(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}", task)

        if match:
            new_email = match.group().lower()

            if email is not None and new_email != email:
                history = []

            email = new_email

        try:
            result = run_agent(
                task,
                verbose=False,
                history=history,
                email=email
            )

            answer = result["answer"]

            print(f"\nАгент: {answer}")
            print(
                f"\n[Шагов: {result['steps']} | "
                f"Токенов: {result['tokens']}]\n"
            )

            if answer and answer != "Превышен лимит шагов":
                history.append({"role": "user", "content": task})
                history.append({"role": "assistant", "content": answer})

                history = history[-10:]

        except Exception as error:
            print(f"Ошибка: {error}")


if __name__ == "__main__":
    main()
