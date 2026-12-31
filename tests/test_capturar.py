"""Prueba capturar.py contra una cámara simulada que falla a propósito."""
import csv
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

PROGRAMA = Path(__file__).resolve().parents[1] / "captura" / "capturar.py"
FOTO = b"\xff\xd8" + b"x" * 500 + b"\xff\xd9"


class Camara(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.pedidos.append(self.path)
        n = len(self.server.pedidos)
        if n == 2:
            return self.send_error(503)
        cuerpo = FOTO[:-2] if n == 3 else FOTO  # la tercera llega cortada
        self.send_response(200)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def log_message(self, *args):
        pass


def ejecutar(*args):
    return subprocess.run([sys.executable, str(PROGRAMA), *args], capture_output=True, text=True, timeout=30)


class TestCapturar(unittest.TestCase):
    def test_sigue_despues_de_los_fallos(self):
        camara = HTTPServer(("127.0.0.1", 0), Camara)
        camara.pedidos = []
        threading.Thread(target=camara.serve_forever, daemon=True).start()
        self.addCleanup(camara.server_close)
        self.addCleanup(camara.shutdown)
        with tempfile.TemporaryDirectory() as tmp:
            r = ejecutar(f"127.0.0.1:{camara.server_port}", "--cada", "0.2", "--horas", str(0.8 / 3600),
                         "--flash", "--salida", tmp)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(next(Path(tmp).glob("*/registro.csv")), newline="") as f:
                filas = list(csv.DictReader(f))
            fotos = sorted(Path(tmp).glob("*/*.jpg"))
            self.assertEqual([bool(f["archivo"]) for f in filas], [True, False, False, True])
            self.assertIn("503", filas[1]["error"])
            self.assertEqual(filas[2]["error"], "JPEG incompleto")
            self.assertEqual([p.read_bytes() for p in fotos], [FOTO, FOTO])
        self.assertEqual(set(camara.pedidos), {"/foto.jpg?flash=1"})

    def test_rechaza_tiempos_invalidos(self):
        self.assertEqual(ejecutar("x", "--cada", "0").returncode, 2)


if __name__ == "__main__":
    unittest.main()
