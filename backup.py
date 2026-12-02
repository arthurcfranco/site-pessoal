import sqlite3
import os
from pathlib import Path
from datetime import datetime, timedelta

os.umask(0o077)

banco = Path("/data/site.db")
pasta = Path("/data/backups")

if not banco.is_file():
    raise FileNotFoundError("Banco de produção não encontrado.")

pasta.mkdir(parents=True, exist_ok=True)

data = datetime.now().strftime("%Y%m%d-%H%M%S")
arquivo = pasta / f"site-{data}.db"
temporario = arquivo.with_suffix(".tmp")

try:
    with sqlite3.connect(banco) as origem:
        with sqlite3.connect(temporario) as destino:
            origem.backup(destino)

            resultado = destino.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            if resultado != "ok":
                raise RuntimeError("Backup corrompido.")

    temporario.replace(arquivo)

finally:
    temporario.unlink(missing_ok=True)

limite = datetime.now() - timedelta(days=30)

for antigo in pasta.glob("site-20*.db"):
    if datetime.fromtimestamp(antigo.stat().st_mtime) < limite:
        antigo.unlink()

print(f"Backup concluído: {arquivo.name}")