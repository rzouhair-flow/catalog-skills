import hashlib
from zipfile import ZipFile

import pytest
from _tools import share


def test_offline_pack(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    share.SUMMARY.parent.mkdir(parents=True)
    share.SUMMARY.write_text("review only")
    path = share.DATA / "gap-fill/2026-12-22-items.csv"
    path.parent.mkdir()
    (path.parent / "CARD.md").touch()
    path.write_text("product_id,description\n1,lamp\n")
    share.pack([path], "pack")
    with ZipFile(next(tmp_path.glob("runs/*.zip"))) as z:
        for line in z.read("SHA256SUMS").decode().splitlines():
            digest, name = line.split("  ")
            assert hashlib.sha256(z.read(name)).hexdigest() == digest
        assert z.read(str(path)) == path.read_bytes()
    path.write_text("token=example")
    with pytest.raises(ValueError, match="possible secret"):
        share.pack([path], "pack")
    with pytest.raises(ValueError):
        share.pack([share.DATA / "raw/cache.json"], "pack")
