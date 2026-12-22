import csv
import hashlib
import io
import json
from zipfile import ZipFile

import httpx
import pytest

from catalog_skills import recovery_assets
from catalog_skills.recovery_assets import (
    capture_pdfs,
    download_asset,
    pdf_images,
    recover_pdf_page,
)
from catalog_skills.recovery_orders import publisher_stock, reconcile_orders

FAMILY = "https://www.fixturemaker.example/collections/988020/flush-mount"


def test_stock_pages_use_published_codes_and_require_complete_pagination(tmp_path):
    captures = []
    for page, code in enumerate(("000141", "41WDCIEM"), 1):
        path = tmp_path / f"stock-{page}.json"
        path.write_text(
            json.dumps(
                {
                    "meta": {"page": {"current": page, "total_pages": 2, "total_results": 2}},
                    "results": [
                        {
                            "id": {"value": "website-only-id"},
                            "family_id": {"value": ["988020"]},
                            "displayed_order_code": {"value": code},
                            "url": {"value": f"{FAMILY}/{code.casefold()}"},
                        }
                    ],
                }
            )
        )
        captures.append(path)
    assert publisher_stock(captures[:1], FAMILY)["complete"] is False
    full = publisher_stock(captures, FAMILY)
    assert full["complete"] is True
    assert [row["code"] for row in full["candidates"]] == ["000141", "41WDCIEM"]
    with pytest.raises(ValueError, match="outside the requested family"):
        publisher_stock(captures, FAMILY, family_id="1000")


def test_rendered_stock_ignores_unrelated_tables_and_controls(tmp_path):
    html = tmp_path / "rendered.html"
    html.write_text(
        "<h2>Specifications</h2><table><tr><th>SKU</th></tr><tr><td>NO</td></tr></table>"
        "<h2>Stock Catalog Numbers</h2><table><tr><th>Catalog Number</th></tr>"
        f'<tr><td><a href="{FAMILY}/aaa">AAA-001</a></td></tr>'
        "<tr><td>Copy</td></tr></table>"
    )
    result = publisher_stock([html], FAMILY, expected_count=1)
    assert [row["code"] for row in result["candidates"]] == ["AAA-001"]
    assert not result["complete"]
    assert result["invalid_rows"] == 1


def test_new_publisher_can_use_flat_json_and_configurable_field_names(tmp_path):
    host = "https://lighting-parts.example"
    capture = tmp_path / "variants.json"
    capture.write_text(
        json.dumps(
            [
                {
                    "family": "FRAME-8",
                    "orderNumber": "0008-G",
                    "pdp": "/store/orderable/0008-g",
                    "id": 40,
                },
                {
                    "family": "FRAME-8",
                    "orderNumber": "0008-W",
                    "pdp": "/store/orderable/0008-w",
                    "id": 41,
                },
            ]
        )
    )
    result = publisher_stock(
        [capture],
        f"{host}/products/frame",
        expected_count=2,
        family_id="FRAME-8",
        code_field="orderNumber",
        family_field="family",
        url_field="pdp",
    )
    assert result["complete"] is True
    assert [row["code"] for row in result["candidates"]] == ["0008-G", "0008-W"]


def test_rendered_table_uses_exact_local_heading_and_canonical_scope(tmp_path):
    html = tmp_path / "rendered.html"
    html.write_text(
        f'<link rel="canonical" href="{FAMILY}">'
        "<h2>Quick Ship</h2><table><tr><th>Part No.</th></tr>"
        "<tr><td>QS-120</td></tr></table>"
    )
    result = publisher_stock([html], FAMILY, expected_count=1, table_heading="Quick Ship")
    assert result["complete"] and result["candidates"][0]["code"] == "QS-120"
    with pytest.raises(ValueError, match="canonical URL"):
        publisher_stock(
            [html], FAMILY.replace("flush-mount", "pendant"), table_heading="Quick Ship"
        )


def test_extensionless_zip_only_writes_pdf_bytes_by_hash(tmp_path):
    source = io.BytesIO()
    pdf = b"%PDF-1.4\nfixture"
    with ZipFile(source, "w") as archive:
        archive.writestr("../../outside", pdf)
        archive.writestr("wrong.pdf", b"<html>Login</html>")
    directory = tmp_path / "assets"
    receipt = capture_pdfs(source.getvalue(), "https://assets.example.com/resource", directory)
    digest = hashlib.sha256(pdf).hexdigest()
    assert [row["sha256"] for row in receipt["pdfs"]] == [digest]
    assert (directory / f"{digest}.pdf").read_bytes() == pdf
    assert not (tmp_path / "outside").exists()
    assert receipt["pdfs"][0]["status"] == "review_required"


def test_public_asset_honors_robots_limits_host_and_does_not_follow_redirects():
    def handler(request):
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nDisallow: /blocked")
        if request.url.path == "/redirect":
            return httpx.Response(302, headers={"Location": "https://other.example.com/file"})
        return httpx.Response(200, stream=httpx.ByteStream(b"%PDF-1.4\nfixture"))

    transport = httpx.MockTransport(handler)
    host = "assets.example.com"
    for url in ("https://other.example.com/pdf", f"https://{host}/blocked"):
        with pytest.raises(ValueError):
            download_asset(url, host, transport=transport)
    with pytest.raises(httpx.HTTPStatusError):
        download_asset(f"https://{host}/redirect", host, transport=transport)
    assert download_asset(f"https://{host}/pdf", host, transport=transport).startswith(b"%PDF")


def test_ocr_uses_native_text_then_one_paid_page_only_when_opted_in(tmp_path, monkeypatch):
    pdf = tmp_path / "product.pdf"
    pdf.write_bytes(b"%PDF-1.4\nfixture")
    calls = []

    def run(args):
        calls.append(args)
        return b"Catalog number: AX-314-B" if args[0] == "pdftotext" else b""

    def paid(image, client):
        calls.append(["mistral", image.name])
        return "Catalog number: AX-314", {"pages_processed": 1}

    monkeypatch.setattr(recovery_assets, "_command", run)
    monkeypatch.setattr(recovery_assets, "_mistral_page", paid)
    assert recover_pdf_page(pdf, 2, expected_code="AX-314-B")["attempts"][0]["method"] == "native"
    assert [call[0] for call in calls] == ["pdftotext"]
    calls.clear()
    assert len(recover_pdf_page(pdf, 2, expected_code="AX-314")["attempts"]) == 2
    assert [call[0] for call in calls] == ["pdftotext", "pdftoppm", "tesseract"]
    calls.clear()
    result = recover_pdf_page(pdf, 2, expected_code="AX-314", mistral=True)
    assert [call[0] for call in calls] == ["pdftotext", "pdftoppm", "tesseract", "mistral"]
    assert "-singlefile" in calls[1] and "350" in calls[1]
    assert result["attempts"][-1]["usage"] == {"pages_processed": 1}
    assert result["status"] == "review_required"


def test_image_review_requires_checksum_and_specific_native_index(tmp_path, monkeypatch):
    pdf = tmp_path / "product.pdf"
    payload = b"%PDF-1.4\nfixture"
    pdf.write_bytes(payload)
    sha = hashlib.sha256(payload).hexdigest()

    def run(args):
        if "-list" in args:
            return b"header\n-----\n 1 0 image 800 400\n 1 1 smask 800 400\n"
        from pathlib import Path

        Path(f"{args[-1]}-000.png").write_bytes(b"fixture image")
        return b""

    monkeypatch.setattr(recovery_assets, "_command", run)
    with pytest.raises(ValueError, match="checksum"):
        pdf_images(pdf, 1, "wrong")
    assert pdf_images(pdf, 1, sha)["candidates"] == [{"index": 0, "width": 800, "height": 400}]
    with pytest.raises(ValueError, match="native image index"):
        pdf_images(pdf, 1, sha, index=1)
    selected = pdf_images(pdf, 1, sha, index=0, out_dir=tmp_path / "images")["selected"]
    assert selected["status"] == "review_required"


def test_reviewed_order_export_requires_one_exact_owner(tmp_path):
    rows = [
        {"manufacturer": "Publisher", "brand": "Line A", "code": "0001", "source_key": "p1"},
        {"manufacturer": "Publisher", "brand": "Line B", "code": "0001", "source_key": "p2"},
    ]
    assert len(reconcile_orders(rows)["held"]) == 2
    path = tmp_path / "orders.csv"
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=[*rows[0], "evidence"])
        writer.writeheader()
        writer.writerow({**rows[0], "evidence": "Dealer price book, page 2"})
    result = reconcile_orders(rows, path)
    assert [row["source_key"] for row in result["reconciled"]] == ["p1"]
    assert result["held"][0]["reason"] == "different_reviewed_owner"


def test_mistral_request_contains_only_the_selected_page(tmp_path, monkeypatch):
    image = tmp_path / "page.png"
    image.write_bytes(b"test page")
    monkeypatch.setenv("MISTRAL_API_KEY", "example")

    def handler(request):
        assert str(request.url) == "https://api.mistral.ai/v1/ocr"
        body = json.loads(request.content)
        assert body["model"] == recovery_assets.MISTRAL_MODEL
        assert body["document"] == {
            "type": "image_url",
            "image_url": "data:image/png;base64,dGVzdCBwYWdl",
        }
        return httpx.Response(
            200,
            json={"pages": [{"markdown": "AX-314"}], "usage_info": {"pages_processed": 1}},
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        assert recovery_assets._mistral_page(image, client) == ("AX-314", {"pages_processed": 1})
