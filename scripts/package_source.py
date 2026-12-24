"""Build two identical, allowlisted source ZIPs, then validate extracted CLI."""
import hashlib
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.0.0"
FILES = (
    "LICENSE", "README.md", "app.py", "exemplo.json", "relatorio_csv.py",
    "docs/CRITERIOS_DE_QUALIDADE.md", "docs/ENGENHARIA_REVERSA.md", "docs/PRIVACIDADE_LOCALIZACAO.md",
    "scripts/package_source.py", "test_app.py", "test_hardening.py", "test_nova_funcao.py",
    "test_regressoes.py", "test_resumo_privado.py", "test_route_strict_types.py",
    "test_route_waypoint_types.py", "test_saida_csv.py", "test_stdin.py",
)


def build(path):
    with zipfile.ZipFile(path, "x", compression=zipfile.ZIP_STORED) as archive:
        for name in sorted(FILES):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, (ROOT / name).read_bytes())


def verify():
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        first, second = base / "1.zip", base / "2.zip"
        build(first)
        build(second)
        assert first.read_bytes() == second.read_bytes()
        print("ZIP", first.stat().st_size, hashlib.sha256(first.read_bytes()).hexdigest())
        target = base / "source"
        with zipfile.ZipFile(first) as archive:
            assert archive.testzip() is None and set(archive.namelist()) == set(FILES)
            archive.extractall(target)
        subprocess.run([sys.executable, "-B", "-m", "unittest", "-q"], cwd=target, check=True)
        example = target / "exemplo.json"
        before = hashlib.sha256(example.read_bytes()).hexdigest()
        command = [sys.executable, str(target / "app.py")]
        result = subprocess.check_output([*command, str(example)])
        assert json.loads(result)["diferenca_segundos"] == 540
        summary = subprocess.check_output([*command, "-", "--resumo"], input=example.read_bytes())
        assert "google_maps" not in json.loads(summary)
        csv = subprocess.check_output([*command, str(example), "--resumo", "--csv"])
        assert b"google_maps" not in csv and b"540.0" in csv
        assert hashlib.sha256(example.read_bytes()).hexdigest() == before
        print("SHA entrada intacto:", before)
        for size in (1024, 100_000, 1_000_000):
            fixture = example.read_bytes().ljust(size)
            elapsed = []
            for _ in range(5):
                start = time.perf_counter()
                subprocess.run([*command, "-", "--resumo"], input=fixture,
                               stdout=subprocess.DEVNULL, check=True)
                elapsed.append((time.perf_counter() - start) * 1000)
            print(f"{size} bytes: mediana {statistics.median(elapsed):.2f} ms")


if __name__ == "__main__":
    if len(sys.argv) == 2:
        build(Path(sys.argv[1]))
    elif len(sys.argv) == 1:
        verify()
    else:
        raise SystemExit("Uso: python scripts/package_source.py [arquivo.zip]")
