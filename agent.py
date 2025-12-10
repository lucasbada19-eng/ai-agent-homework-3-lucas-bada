import os
from dotenv import load_dotenv
from openai import OpenAI

from database import init_db, add_note, list_notes, search_notes

# Načtení klíče
load_dotenv()
client = OpenAI()

# Placeholder – nemusíš mít nic
VECTOR_STORE_IDS = ["placeholder"]

# Systémové instrukce
SYSTEM_INSTRUCTIONS = """
Jsi český AI agent. Odpovídej česky.
Používej tyto nástroje:
1) code_interpreter – výpočty, tabulky, analýzy.
2) web_search – hledání aktuálních informací na webu.
3) file_search – hledání v dokumentech uživatele.

Také zvládáš práci s databází:
save: <text> – uložit poznámku
list – vypsat všechny poznámky
search: <slovo> – vyhledat poznámky
"""


def ask_llm(message: str) -> str:
    response = client.responses.create(
        model="gpt-5.1",
        instructions=SYSTEM_INSTRUCTIONS,
        tools=[
            {"type": "code_interpreter"},
            {"type": "web_search"},
            {"type": "file_search", "vector_store_ids": VECTOR_STORE_IDS},
        ],
        input=message,
    )
    return response.output_text


def handle_db_save(text: str) -> str:
    note_id = add_note(text)
    return f"Poznámka uložena (ID: {note_id})."


def handle_db_list() -> str:
    rows = list_notes()
    if not rows:
        return "V databázi nejsou žádné poznámky."
    result = "\n".join(f"{_id}: {content} ({created})" for _id, content, created in rows)
    return "Seznam poznámek:\n" + result


def handle_db_search(keyword: str) -> str:
    rows = search_notes(keyword)
    if not rows:
        return f"Nenalezeny žádné poznámky obsahující '{keyword}'."
    result = "\n".join(f"{_id}: {content} ({created})" for _id, content, created in rows)
    return "Výsledky hledání:\n" + result


def main():
    init_db()

    print("AI Agent – dostupné příkazy:")
    print("save: <text>")
    print("search: <slovo>")
    print("list")
    print("exit")
    print()

    while True:
        user_input = input("Ty: ").strip()

        if user_input.lower() in {"exit", "quit"}:
            print("Agent: Nashledanou.")
            break

        if user_input.startswith("save:"):
            print(handle_db_save(user_input[5:].strip()))
        elif user_input.startswith("search:"):
            print(handle_db_search(user_input[7:].strip()))
        elif user_input == "list":
            print(handle_db_list())
        else:
            print(ask_llm(user_input))


if __name__ == "__main__":
    main()
