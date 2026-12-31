#!/usr/bin/env python3
"""Guarda una foto del medidor cada cierto tiempo y registra cada intento en CSV.

Uso: python3 captura/capturar.py 192.168.1.50 [--cada 60] [--horas 24] [--flash] [--salida CARPETA]
"""
import argparse
import csv
import time
import urllib.request
from datetime import datetime
from pathlib import Path

DATOS = Path(__file__).resolve().parent / "datos"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("host", help="IP que muestra el ESP32-CAM")
    p.add_argument("--cada", type=float, default=60, help="segundos entre fotos")
    p.add_argument("--horas", type=float, default=24)
    p.add_argument("--flash", action="store_true")
    p.add_argument("--salida", type=Path, default=DATOS, help="carpeta donde guardar")
    a = p.parse_args()
    if a.cada <= 0 or a.horas <= 0:
        p.error("--cada y --horas deben ser mayores que cero")

    carpeta = a.salida / datetime.now().strftime("%Y%m%d-%H%M%S")
    carpeta.mkdir(parents=True)
    url = f"http://{a.host}/foto.jpg?flash={int(a.flash)}"
    total = max(1, round(a.horas * 3600 / a.cada))
    inicio = time.monotonic()
    buenas = 0
    print(f"{total} fotos en {carpeta}. Ctrl+C para parar.")

    with open(carpeta / "registro.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["fecha_hora", "archivo", "bytes", "error", "lectura_kwh"])
        try:
            for n in range(total):
                time.sleep(max(0, inicio + n * a.cada - time.monotonic()))
                ahora = datetime.now().astimezone()
                nombre, tam, error = "", 0, ""
                try:
                    with urllib.request.urlopen(url, timeout=20) as r:
                        foto = r.read()
                    if not (foto.startswith(b"\xff\xd8") and b"\xff\xd9" in foto[-64:]):
                        raise ValueError("JPEG incompleto")
                    nombre = ahora.strftime("%Y%m%d-%H%M%S-%f")[:-3] + ".jpg"
                    (carpeta / nombre).write_bytes(foto)
                    tam = len(foto)
                    buenas += 1
                except Exception as e:  # un fallo no debe detener las 24 horas
                    nombre, tam, error = "", 0, str(e) or type(e).__name__
                w.writerow([ahora.isoformat(timespec="seconds"), nombre, tam, error, ""])
                f.flush()
                print(f"[{n + 1}/{total}] {nombre or 'FALLO: ' + error}", flush=True)
        except KeyboardInterrupt:
            print("\nDetenido.")
    print(f"Fotos buenas: {buenas}. Carpeta: {carpeta}")


if __name__ == "__main__":
    main()
