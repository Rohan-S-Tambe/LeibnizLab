
from pathlib import Path
from urllib.request import urlretrieve

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

BASE_URL = "https://huggingface.co/datasets/VLyb/YAGO3-10/resolve/main"

FILES = ["train.csv", "valid.csv", "test.csv"]

for filename in FILES:
    url = f"{BASE_URL}/{filename}?download=true"
    destination = DATA_DIR / filename

    print(f"Downloading {filename}...")
    urlretrieve(url, destination)
    print(f"Downloaded {filename} successfully.")

print("\nYAGO3-10 download complete!")
