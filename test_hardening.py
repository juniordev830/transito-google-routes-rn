"""Safety regressions with synthetic inputs and no external requests."""
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from http.client import IncompleteRead

from app import consulta_google, rota

ROOT = Path(__file__).resolve().parent
EXAMPLE = (ROOT / "exemplo.json").read_bytes()


class HardeningTests(unittest.TestCase):
    def cli(self, *args, payload=None):
        return subprocess.run([sys.executable, str(ROOT / "app.py"), *args],
                              input=payload, capture_output=True, timeout=3)

    def test_google_file_cannot_authorize_network(self):
        from app import main
        for fonte in ("google", " google "):
            data = {"origem": "Fictício A", "destino": "Fictício B", "fonte": fonte}
            with self.subTest(fonte=fonte), patch("app.consulta_google") as consulta, \
                 patch("sys.argv", ["app.py", "-"]), \
                 patch("sys.stdin", io.TextIOWrapper(io.BytesIO(json.dumps(data).encode()))), \
                 patch("sys.stderr", new=io.StringIO()) as stderr, self.assertRaises(SystemExit) as exit:
                main()
            self.assertEqual(exit.exception.code, 2)
            self.assertIn("--permitir-google", stderr.getvalue())
            consulta.assert_not_called()

    def test_symlink_not_read(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "entrada"
            path.symlink_to(ROOT / "exemplo.json")
            result = self.cli(str(path))
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")

    def test_address_controls_and_surrogates(self):
        for text in ("\nEndereço", "A\x85B", "A\x9fB", "A\ud800B"):
            with self.subTest(text=repr(text)), self.assertRaises(ValueError):
                rota(text, "Destino")

    def test_reject_non_utf8_json(self):
        result = self.cli("-", payload=EXAMPLE.decode().encode("utf-16"))
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")

    def test_connection_errors_do_not_expose_provider(self):
        def abrir(*args, **kwargs):
            raise IncompleteRead(b"SEGREDO_FICTICIO")
        with patch.dict("os.environ", {"GOOGLE_MAPS_API_KEY": "fixture"}):
            with self.assertRaisesRegex(ValueError, "^Falha de conexão com Google Routes"):
                consulta_google("Origem", "Destino", abrir=abrir)

    def test_redirect_handler_never_follows_destination(self):
        from app import SemRedirecionamento
        handler = SemRedirecionamento()
        self.assertIsNone(handler.redirect_request(None, None, 302, "", {}, "https://invalid.example"))

    def test_explicit_permission_and_attribution(self):
        from app import main, run
        from relatorio_csv import escrever_csv
        data = {"origem": "Fictício A", "destino": "Fictício B", "fonte": "google"}
        response = {"routes": [{"duration": "90s", "staticDuration": "60s", "distanceMeters": 50}]}
        output = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        with patch("app.consulta_google", return_value=response) as consulta:
            result = run(data, resumo=True)
            self.assertEqual(result["atribuicao"], "Google Maps")
            csv = io.StringIO()
            escrever_csv(result, csv, incluir_links=False)
            self.assertIn('"atribuicao"', csv.getvalue())
            self.assertIn('"Google Maps"', csv.getvalue())
            consulta.reset_mock()
            with patch("sys.argv", ["app.py", "-", "--permitir-google", "--resumo"]), \
                 patch("sys.stdin", io.TextIOWrapper(io.BytesIO(json.dumps(data).encode()))), \
                 patch("sys.stdout", output):
                main()
            consulta.assert_called_once_with("Fictício A", "Fictício B")
            output.flush()
            self.assertEqual(json.loads(output.buffer.getvalue())["atribuicao"], "Google Maps")
