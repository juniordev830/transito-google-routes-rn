import csv
import io
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from app import consulta_google, run

APP = Path(__file__).with_name("app.py")
MARKER = "ENDERECO_FICTICIO_RESERVADO"


def fixture():
    return {"origem": MARKER, "destino": "Destino fictício", "fonte": "demonstracao",
            "diagnostico": True, "resposta_exemplo": {
                "routes": [{"duration": "90s", "staticDuration": "60s", "distanceMeters": 1000}],
                "fallbackInfo": {"reason": "SERVER_ERROR", "extra": MARKER}}}


class ResumoPrivadoTests(unittest.TestCase):
    def test_resumo_json_csv_sem_enderecos_ou_metadados(self):
        data = json.dumps(fixture())
        args = [sys.executable, str(APP), "-"]
        summary = subprocess.run([*args, "--resumo"], input=data, text=True, capture_output=True)
        self.assertEqual(summary.returncode, 0, summary.stderr)
        expected = {"fonte": "demonstracao", "duracao_segundos": 90.0,
                    "base_segundos": 60.0, "diferenca_segundos": 30.0, "distancia_metros": 1000,
                    "calculo_alternativo": True, "variacao_percentual": 50.0,
                    "duracao_minutos": 1.5, "base_minutos": 1.0}
        self.assertEqual(json.loads(summary.stdout), expected)
        self.assertNotIn(MARKER, summary.stdout)
        table = subprocess.run([*args, "--resumo", "--csv"], input=data, text=True, capture_output=True)
        self.assertEqual(table.returncode, 0, table.stderr)
        rows = list(csv.DictReader(io.StringIO(table.stdout), delimiter=";"))
        self.assertEqual(rows, [{"fonte": "demonstracao", "duracao_segundos": "90.0",
                                 "base_segundos": "60.0", "diferenca_segundos": "30.0",
                                 "distancia_metros": "1000"}])
        self.assertNotIn(MARKER, table.stdout)
        self.assertNotIn("google_maps", table.stdout)

    def test_resumo_de_arquivo_preserva_bytes_e_saida_legada(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "entrada.json"
            original = json.dumps(fixture(), ensure_ascii=False).encode("utf-8")
            path.write_bytes(original)
            baseline = json.loads(subprocess.check_output([sys.executable, str(APP), str(path)]))
            self.assertIn("google_maps", baseline)
            self.assertEqual(baseline["calculo_alternativo"]["extra"], MARKER)
            summary = json.loads(subprocess.check_output(
                [sys.executable, str(APP), str(path), "--resumo"]))
            self.assertNotIn("google_maps", summary)
            self.assertEqual(summary["diferenca_segundos"], baseline["diferenca_segundos"])
            self.assertTrue(summary["calculo_alternativo"])
            self.assertEqual(path.read_bytes(), original)

    def test_resposta_json_de_provedor_estrita_sem_rede(self):
        with patch.dict("os.environ", {"GOOGLE_MAPS_API_KEY": "fixture-sem-rede"}):
            for raw in (b'{"routes":[],"routes":[]}', b'{"routes":[],"extra":NaN}',
                        b'{"routes":[],"extra":"\xff"}', b'{"routes":[],"extra":"\\ud800"}'):
                with self.subTest(raw=raw):
                    with self.assertRaisesRegex(ValueError, "Resposta JSON inválida"):
                        consulta_google("Origem fictícia", "Destino fictício",
                                       abrir=lambda *a, **kw: io.BytesIO(raw))
        data = fixture()
        data["resposta_exemplo"]["fallbackInfo"] = [MARKER]
        with self.assertRaisesRegex(ValueError, "fallbackInfo"):
            run(data)

    def test_relatorio_invalido_falha_sem_traceback_ou_saida(self):
        data = fixture()
        data["resposta_exemplo"]["fallbackInfo"] = {"extra": "\ud800"}
        for extra in ((), ("--csv",), ("--resumo",)):
            result = subprocess.run([sys.executable, str(APP), "-", *extra],
                                    input=json.dumps(data), text=True, capture_output=True)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertEqual(result.stdout, "")
            self.assertNotIn("Traceback", result.stderr)
            self.assertNotIn(MARKER, result.stderr)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "FIFO não disponível")
    def test_recusa_fifo_sem_aguardar_escritor(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / MARKER
            os.mkfifo(path)
            result = subprocess.run(
                [sys.executable, str(APP), str(path), "--resumo"],
                text=True, capture_output=True, timeout=2)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertIn("arquivo de entrada", result.stderr)
            self.assertNotIn(MARKER, result.stderr)
