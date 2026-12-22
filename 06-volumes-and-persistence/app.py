from datetime import datetime, timezone
from pathlib import Path

DATA_DIR = Path("/data")
DATA_FILE = DATA_DIR / "visits.txt"


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    with DATA_FILE.open("a", encoding="utf-8") as f:
        f.write(f"Container run at: {timestamp}\n")

    lines = DATA_FILE.read_text(encoding="utf-8").splitlines()
    print(f"Total recorded runs: {len(lines)}")
    for line in lines:
        print(f"  - {line}")


if __name__ == "__main__":
    main()
