import os
from pathlib import Path


def main():
    print(f"Running as UID={os.getuid()}, GID={os.getgid()}")

    output_file = Path("/app/output.txt")
    output_file.write_text("Written safely by non-root user!\n", encoding="utf-8")
    print(f"Successfully wrote to {output_file}")


if __name__ == "__main__":
    main()
