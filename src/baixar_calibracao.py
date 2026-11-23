"""Baixa do CVRPLIB as instâncias de calibração (A-n33-k5, A-n54-k7, X-n125-k30) para data/raw/.

Se o download automático falhar, baixe manualmente os arquivos .vrp e .sol em
https://galgos.inf.puc-rio.br/cvrplib/ (conjuntos A e X) e salve em data/raw/.
"""
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
FILES = {"A-n33-k5": "A", "A-n54-k7": "A", "X-n125-k30": "X"}
PATTERNS = [
    "https://galgos.inf.puc-rio.br/cvrplib/index.php/en/instances?download={name}.{ext}",
    "http://vrp.galgos.inf.puc-rio.br/media/com_vrp/instances/{set}/{name}.{ext}",
    "https://raw.githubusercontent.com/PyVRP/Instances/main/CVRP/{name}.{ext}",
]

ok = True
for name, s in FILES.items():
    for ext in ("vrp", "sol"):
        dest = RAW / f"{name}.{ext}"
        if dest.exists():
            continue
        for pat in PATTERNS:
            url = pat.format(name=name, ext=ext, set=s)
            try:
                data = urllib.request.urlopen(url, timeout=30).read().decode("utf-8", "replace")
            except Exception:
                continue
            if (ext == "vrp" and "DIMENSION" in data) or (ext == "sol" and "Route" in data):
                dest.write_text(data)
                print("baixado:", dest.name, "de", url)
                break
        else:
            ok = False
            print("FALHOU:", dest.name)
print("tudo certo" if ok else "baixe manualmente os arquivos que falharam (ver docstring)")
