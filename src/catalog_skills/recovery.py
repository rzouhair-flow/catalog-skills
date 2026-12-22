"""Recover evidence for held catalog rows without publishing or mutating Catalog."""

import argparse
import json
import subprocess
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import BadZipFile

import httpx

from .recovery_assets import _read_asset, capture_pdfs, download_asset, pdf_images, recover_pdf_page
from .recovery_orders import publisher_stock, reconcile_orders
from .tenant_orders import match_tenant_orders


def _asset(args):
    if args.file is not None:
        data = _read_asset(args.file)
    else:
        if not args.approved_host:
            raise ValueError("A download requires --approved-host for the publisher file host")
        data = download_asset(args.url, args.approved_host)
    return capture_pdfs(data, args.url, args.out_dir)


def _orders(args):
    with args.candidates.open(encoding="utf-8") as stream:
        return reconcile_orders(map(json.loads, stream), args.reviewed_orders)


def _tenant_orders(args):
    with (
        args.candidates.open(encoding="utf-8") as candidates,
        args.export.open(encoding="utf-8") as export,
    ):
        return match_tenant_orders(
            map(json.loads, candidates), map(json.loads, export), args.tenant_id
        )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    stock = commands.add_parser("stock", help="Replay a publisher's captured stock pages")
    stock.add_argument("--family-url", required=True)
    stock.add_argument("--expected-count", type=int)
    stock.add_argument("--family-id", help="Publisher's family identifier for captured JSON")
    stock.add_argument("--code-field", default="displayed_order_code")
    stock.add_argument("--family-field", default="family_id")
    stock.add_argument("--url-field", default="url")
    stock.add_argument("--table-heading", help="Exact visible heading for captured HTML")
    stock.add_argument("captures", nargs="+", type=Path)
    stock.set_defaults(
        run=lambda a: publisher_stock(
            a.captures,
            a.family_url,
            expected_count=a.expected_count,
            family_id=a.family_id,
            code_field=a.code_field,
            family_field=a.family_field,
            url_field=a.url_field,
            table_heading=a.table_heading,
        )
    )

    asset = commands.add_parser("asset", help="Capture PDF bytes and unpack PDF members from ZIPs")
    asset.add_argument("--url", required=True, help="Public publisher provenance URL")
    asset.add_argument("--file", type=Path, help="Saved response from an exact download control")
    asset.add_argument("--approved-host", help="Explicitly approved host when downloading")
    asset.add_argument("--out-dir", required=True, type=Path)
    asset.set_defaults(run=_asset)

    ocr = commands.add_parser("ocr", help="Review one PDF page with native text, then OCR")
    ocr.add_argument("pdf", type=Path)
    ocr.add_argument("--page", type=int, required=True)
    ocr.add_argument("--expected-code")
    ocr.add_argument("--force-ocr", action="store_true", help="Re-read unclear native text")
    ocr.add_argument("--mistral", action="store_true", help="Allow one paid image page if needed")
    ocr.set_defaults(
        run=lambda a: recover_pdf_page(
            a.pdf, a.page, expected_code=a.expected_code, force_ocr=a.force_ocr, mistral=a.mistral
        )
    )

    images = commands.add_parser("images", help="Inspect or recover an image from a verified PDF")
    images.add_argument("pdf", type=Path)
    images.add_argument("--sha256", required=True)
    images.add_argument("--page", type=int, required=True)
    images.add_argument("--index", type=int)
    images.add_argument("--out-dir", type=Path)
    images.set_defaults(
        run=lambda a: pdf_images(a.pdf, a.page, a.sha256, index=a.index, out_dir=a.out_dir)
    )

    orders = commands.add_parser("orders", help="Hold conflicts or resolve them with a review CSV")
    orders.add_argument("--candidates", required=True, type=Path)
    orders.add_argument("--reviewed-orders", type=Path)
    orders.set_defaults(run=_orders)

    tenant_orders = commands.add_parser(
        "tenant-orders", help="Match configurations against a read-only tenant export"
    )
    tenant_orders.add_argument("--tenant-id", required=True)
    tenant_orders.add_argument("--candidates", required=True, type=Path)
    tenant_orders.add_argument("--export", required=True, type=Path)
    tenant_orders.set_defaults(run=_tenant_orders)

    args = parser.parse_args(argv)
    try:
        if args.command == "asset" and not urlsplit(args.url).hostname:
            raise ValueError("Provide a public publisher URL")
        result = args.run(args)
    except (httpx.HTTPError, subprocess.SubprocessError, OSError, BadZipFile) as error:
        parser.exit(1, f"Recovery stopped ({type(error).__name__}). The row needs review.\n")
    except (KeyError, TypeError, ValueError) as error:
        # Avoid printing provider responses or signed URLs from untrusted captures.
        parser.exit(1, f"Invalid recovery input ({type(error).__name__}). Check --help.\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
