"""Rebuild the static browser derivative from the saved exact study."""
from pathlib import Path
import json,hashlib,base64,re
ROOT=Path(__file__).resolve().parent
inputs=json.loads((ROOT/'study/inputs.json').read_text());raw=(ROOT/'results/study.json').read_bytes();results=json.loads(raw);seal=json.loads((ROOT/'analysis/protocol-seal.json').read_text())
for name in ['inputs','protocol']:assert hashlib.sha256((ROOT/f'study/{name}.json').read_bytes()).hexdigest()==seal[name+'_sha256']
metadata=json.loads((ROOT/'src/sources.json').read_text())
obj=dict(schema=1,origin=inputs['origin'],raw_sha256=hashlib.sha256(raw).hexdigest(),protocol_sha256=seal['protocol_sha256'],inputs_sha256=seal['inputs_sha256'],sources=metadata,summary=results['summary'],cases=[dict(**a,result=b) for a,b in zip(inputs['cases'],results['cases'])])
site=ROOT/'website';site.mkdir(exist_ok=True)
data=(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n').encode();(site/'study.json').write_bytes(data)
js=(ROOT/'src/app.js').read_text();js=re.sub(r"const DATA_SHA='[^']+';",f"const DATA_SHA='{hashlib.sha256(data).hexdigest()}';",js).encode();app='app.'+hashlib.sha256(js).hexdigest()[:16]+'.js'
for old in site.glob('app*.js'):old.unlink()
(site/app).write_bytes(js);sri='sha384-'+base64.b64encode(hashlib.sha384(js).digest()).decode();html=(ROOT/'src/index.html').read_text().replace('<script src="app.js" defer>',f'<script src="{app}" integrity="{sri}" crossorigin="anonymous" defer>');(site/'index.html').write_text(html);(site/'style.css').write_bytes((ROOT/'src/style.css').read_bytes());(site/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found — Neighbor Lens</title><body><main><h1>This page is not in the study.</h1><p><a href="/neighbor-lens/">Return to Neighbor Lens</a> to explore the saved cases.</p></main></body></html>\n');print(app,hashlib.sha256(data).hexdigest())
