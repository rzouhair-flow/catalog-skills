import io
import json
from zipfile import ZipFile

from catalog_skills.import_readiness import ImportEvidence, order_code


def test_archive_requires_a_product_scoped_pdf_and_saved_image():
    archive_bytes = io.BytesIO()
    with ZipFile(archive_bytes, "w") as archive:
        docs = []
        pages = []
        for key, text, http_status in [
            ("valid", "Catalog number: AX-314\nTechnical specifications", 200),
            ("wrong_product", "Catalog number: AX-314-B\nTechnical specifications", 200),
            ("certificate", "CERTIFICATE OF COMPLIANCE\nModel: AX-314", 200),
            ("preview", "Catalog number: AX-314", None),
            ("numeric_sku", "Catalog number: 141", 200),
            ("dimension", "Width: 141 mm", 200),
        ]:
            file = f"files/{key}.pdf"
            archive.writestr(file, b"%PDF-1.7")
            docs.append(
                {
                    "source_key": key,
                    "source_url": f"https://publisher.test/{key}",
                    "kind": "spec_sheet",
                    "status": "saved",
                    "http_status": http_status,
                    "content_type": "application/pdf",
                    "file": file,
                    "sha256": key,
                }
            )
            pages.append({"sha256": key, "text": text})
        archive.writestr("images/valid.webp", b"image fixture")
        images = [
            {
                "source_key": "valid",
                "source_url": "https://publisher.test/image",
                "status": "saved",
                "file": "images/valid.webp",
                "sha256": "stored-image",
                "width": 640,
                "height": 480,
            }
        ]
        for name, rows in [
            ("documents.jsonl", docs),
            ("document-first-pages.jsonl", pages),
            ("product-images.jsonl", images),
        ]:
            archive.writestr(name, "\n".join(map(json.dumps, rows)))

    with ZipFile(archive_bytes) as archive:
        evidence = ImportEvidence(archive)

    assert evidence.has_spec_sheet(("valid",), "https://publisher.test/valid", "AX-314")
    assert evidence.has_spec_sheet(("numeric_sku",), "https://publisher.test/numeric_sku", "141")
    assert not evidence.has_spec_sheet(("dimension",), "https://publisher.test/dimension", "141")
    assert not evidence.has_spec_sheet(("unrelated",), "https://publisher.test/valid", "AX-314")
    for key in ("wrong_product", "certificate", "preview"):
        assert not evidence.has_spec_sheet((key,), f"https://publisher.test/{key}", "AX-314")
    assert evidence.has_image(("valid",), "https://publisher.test/image")
    assert not evidence.has_image(("unrelated",), "https://publisher.test/image")


def test_placeholders_are_held_without_rejecting_published_numeric_codes():
    assert order_code(" Copy ") is None
    assert order_code("submittal") is None
    assert order_code(" ") is None
    assert order_code(" 00141 ") == "00141"
