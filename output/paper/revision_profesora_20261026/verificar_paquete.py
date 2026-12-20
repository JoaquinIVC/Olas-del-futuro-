"""Comprueba las huellas SHA-256 del paquete extraido; no ejecuta analisis."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
manifest = json.loads((ROOT / "MANIFIESTO_SHA256.json").read_text(encoding="utf-8"))
errors = []
for item in manifest["archivos"]:
    path = ROOT / item["ruta"]
    if not path.is_file():
        errors.append(f"Falta: {item['ruta']}")
        continue
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if path.stat().st_size != item["bytes"] or digest != item["sha256"]:
        errors.append(f"No coincide: {item['ruta']}")
print(f"Verificados: {len(manifest['archivos']) - len(errors)}/{len(manifest['archivos'])}")
if errors:
    raise SystemExit("\n".join(errors))
