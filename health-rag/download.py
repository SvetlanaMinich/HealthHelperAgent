"""Download the documents listed in data/sources.json into data/raw."""
import gzip
import json
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

DATA = Path(__file__).parent / "data"
RAW = DATA / "raw"


def main():
    RAW.mkdir(exist_ok=True)
    sources = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))
    for source in sources:
        if list(RAW.glob(f"{source['id']}.*")):
            continue
        request = Request(source["url"], headers={"User-Agent": "health-rag/0.1"})
        try:
            with urlopen(request, timeout=30) as response:
                body = response.read()
        except (URLError, TimeoutError) as error:
            print(f"FAILED {source['id']}: {error}")
            continue
        # pacjent.gov.pl sometimes sends gzip even when it was not requested
        if body.startswith(b"\x1f\x8b"):
            body = gzip.decompress(body)
        suffix = "pdf" if body.startswith(b"%PDF") else "html"
        (RAW / f"{source['id']}.{suffix}").write_bytes(body)
        time.sleep(0.5)
    print(f"{len(list(RAW.iterdir()))} of {len(sources)} documents in {RAW}")


if __name__ == "__main__":
    main()
