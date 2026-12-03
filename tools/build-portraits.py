"""Build portraits.jpg (an 8 x 4 atlas of 192 px tiles) and roster.json from the council's catalogue.

python3 tools/build-portraits.py [cache-dir]

Every file is fetched from the council's blossom server and checked against its SHA-256. The first two
entries stay rootzoll and darren, so saved player profiles keep their rider; the rest follow by name.
"""
import hashlib
import io
import json
from pathlib import Path
import sys
import urllib.request

from PIL import Image, ImageOps

INDEX = 'https://join.600.wtf/blossom-index.json'
root = Path(__file__).resolve().parents[1]
cache = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / '.cache/pecking-order/portraits')
cache.mkdir(parents=True, exist_ok=True)
with urllib.request.urlopen(INDEX, timeout=45) as response:
    index = json.load(response)
people = sorted(index['characters'], key=lambda c: (c['charId'] != 'rootzoll', c['charId'] != 'darren', c['name'].lower()))
atlas = Image.new('RGB', (8 * 192, 4 * 192))
roster = []
for i, person in enumerate(people):
    files = {f['slot']: f for f in person['files']}
    source = files['homepage']
    path = cache / (person['charId'] + '.portrait')
    if not path.exists():
        with urllib.request.urlopen(source['url'], timeout=45) as response:
            path.write_bytes(response.read())
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == source['sha256'], path
    tile = ImageOps.fit(Image.open(io.BytesIO(data)).convert('RGB'), (192, 192), method=Image.Resampling.LANCZOS)
    atlas.paste(tile, (i % 8 * 192, i // 8 * 192))
    roster.append(dict(id=person['charId'], name=person['name'], role=person['role'], portrait=source['url'],
                       model=files['model']['url']))
atlas.save(root / 'portraits.jpg', quality=92)
(root / 'roster.json').write_text(json.dumps(roster, indent=2) + '\n')
