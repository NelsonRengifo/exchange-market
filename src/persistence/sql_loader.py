from pathlib import Path

SQL_ROOT = Path(__file__).resolve().parent.parent / "sql"

def load_sql(folder: str, file_name: str) -> str:

    filepath = f"{SQL_ROOT}/{folder}/{file_name}.sql"

    with open(filepath, mode="r", encoding="utf-8") as file:
        return file.read()
