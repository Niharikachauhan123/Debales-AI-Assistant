import os
import subprocess
import sys


def run(command: str):
    print(f"\nRunning: {command}")
    subprocess.run(command, shell=True, check=True)


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    run(f"{sys.executable} -m app.scraper")
    run(f"{sys.executable} -m app.rag")
    print("\nSetup completed successfully. Now run: python -m app.main")
