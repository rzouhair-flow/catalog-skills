"""Bounded public asset capture and local PDF review helpers."""

import base64
import hashlib
import io
import os
import re
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser
from zipfile import ZipFile, is_zipfile

import httpx

MAX_ASSET_BYTES = 40 * 1024 * 1024
_AGENT = "CatalogSkills"
MISTRAL_MODEL = "mistral-ocr-4-1"


def _public_url(url, approved_host):
    parts = urlsplit(url)
    if (
        parts.scheme != "https"
        or parts.hostname != approved_host
        or parts.username is not None
        or parts.password is not None
        or parts.port not in (None, 443)
        or "x-amz-" in parts.query.casefold()
    ):
        raise ValueError("Expected an unsigned HTTPS URL on the explicitly approved publisher host")
    return parts


def download_asset(url, approved_host, *, transport=None):
    parts = _public_url(url, approved_host)
    robots = RobotFileParser()
    with httpx.Client(
        headers={"User-Agent": _AGENT, "Accept-Encoding": "identity"},
        timeout=25,
        follow_redirects=False,
        transport=transport,
    ) as client:
        rules = client.get(f"https://{parts.netloc}/robots.txt")
        if rules.status_code != 404:
            rules.raise_for_status()
            robots.parse(rules.text.splitlines())
            if not robots.can_fetch(_AGENT, url):
                raise ValueError("Publisher robots.txt excludes this asset")
        delay = robots.crawl_delay(_AGENT) or robots.crawl_delay("*") or 0
        if delay > 60:
            raise ValueError("Publisher delay exceeds 60 seconds; use the manual capture")
        time.sleep(delay)
        data = bytearray()
        with client.stream("GET", url) as response:
            response.raise_for_status()
            for chunk in response.iter_raw():
                data.extend(chunk)
                if len(data) > MAX_ASSET_BYTES:
                    raise ValueError("Publisher asset exceeds the download limit")
    return bytes(data)


def _read_asset(path):
    with path.open("rb") as stream:
        data = stream.read(MAX_ASSET_BYTES + 1)
    if len(data) > MAX_ASSET_BYTES:
        raise ValueError("Asset exceeds 40 MiB")
    return data


def _save_bytes(directory, payload, extension):
    digest = hashlib.sha256(payload).hexdigest()
    directory.mkdir(parents=True, exist_ok=True)
    file = directory / f"{digest}.{extension}"
    if file.is_symlink():
        raise ValueError("Output path is a symlink")
    try:
        with file.open("xb") as stream:
            stream.write(payload)
    except FileExistsError as error:
        if _read_asset(file) != payload:
            raise ValueError("Existing asset disagrees with its checksum") from error
    return {"file": str(file), "sha256": digest, "bytes": len(payload)}


def capture_pdfs(payload, source_url, directory):
    """Read bytes by signature and save only bounded PDF members by content hash."""
    if len(payload) > MAX_ASSET_BYTES:
        raise ValueError("Publisher asset exceeds the download limit")
    source = urlsplit(source_url)
    _public_url(source_url, source.hostname)
    if source.hostname is None:
        raise ValueError("Publisher URL must include a host")
    origin_sha = hashlib.sha256(payload).hexdigest()
    if payload.startswith(b"%PDF-"):
        assets = [(None, payload)]
    elif is_zipfile(io.BytesIO(payload)):
        with ZipFile(io.BytesIO(payload)) as archive:
            members = archive.infolist()
            if len(members) > 1000 or sum(member.file_size for member in members) > MAX_ASSET_BYTES:
                raise ValueError("ZIP exceeds the member or unpacked size limit")
            assets = []
            for member in members:
                if member.is_dir():
                    continue
                with archive.open(member) as stream:
                    prefix = stream.read(5)
                    if prefix == b"%PDF-":
                        assets.append((member.filename, prefix + stream.read()))
    else:
        raise ValueError("Publisher response is neither a PDF nor a ZIP")
    return {
        "source_url": source_url,
        "source_sha256": origin_sha,
        "pdfs": [
            {"member": label, **_save_bytes(directory, data, "pdf"), "status": "review_required"}
            for label, data in assets
        ],
    }


def _command(args):
    return subprocess.run(args, check=True, capture_output=True, timeout=45).stdout


def _contains_code(text, code):
    return bool(re.search(rf"(?<![\w./-]){re.escape(code)}(?![\w./-])", text, re.I))


def _mistral_page(image, client):
    key = os.environ.get("MISTRAL_API_KEY")
    if not key:
        raise ValueError("Set MISTRAL_API_KEY before opting in to paid OCR")
    encoded = base64.b64encode(_read_asset(image)).decode("ascii")
    response = client.post(
        "https://api.mistral.ai/v1/ocr",
        headers={"Authorization": f"Bearer {key}"},
        json={
            "model": MISTRAL_MODEL,
            "document": {"type": "image_url", "image_url": f"data:image/png;base64,{encoded}"},
            "include_image_base64": False,
            "table_format": "markdown",
        },
    )
    response.raise_for_status()
    body = response.json()
    if len(body["pages"]) != 1:
        raise ValueError("Expected exactly one OCR page")
    return body["pages"][0]["markdown"], body.get("usage_info")


def recover_pdf_page(pdf, page, *, expected_code=None, force_ocr=False, mistral=False):
    if not 1 <= page <= 1000:
        raise ValueError("PDF page must be between 1 and 1000")
    data = _read_asset(pdf)
    if not data.startswith(b"%PDF-"):
        raise ValueError("Expected PDF bytes")
    text = _command(["pdftotext", "-f", str(page), "-l", str(page), "-layout", str(pdf), "-"])
    native = text.decode("utf-8", errors="replace").strip()
    attempts = [{"method": "native", "text": native[:20000]}]

    def usable(candidate):
        return _contains_code(candidate, expected_code) if expected_code else bool(candidate)

    if force_ocr or not usable(native):
        with TemporaryDirectory() as temp:
            prefix = Path(temp) / "page"
            image = prefix.with_suffix(".png")
            _command(
                [
                    "pdftoppm",
                    "-f",
                    str(page),
                    "-l",
                    str(page),
                    "-singlefile",
                    "-r",
                    "350",
                    "-gray",
                    "-png",
                    str(pdf),
                    str(prefix),
                ]
            )
            ocr = _command(["tesseract", str(image), "stdout", "--psm", "11"])
            local = ocr.decode("utf-8", errors="replace").strip()
            attempts.append({"method": "tesseract", "text": local[:20000]})
            if mistral and not usable(local):
                with httpx.Client(timeout=45) as client:
                    cloud, usage = _mistral_page(image, client)
                attempts.append({"method": MISTRAL_MODEL, "text": cloud[:20000], "usage": usage})
    return {
        "pdf_sha256": hashlib.sha256(data).hexdigest(),
        "page": page,
        "expected_code": expected_code,
        "attempts": attempts,
        "status": "review_required",
    }


def pdf_images(pdf, page, expected_sha, *, index=None, out_dir=None):
    if not 1 <= page <= 1000:
        raise ValueError("PDF page must be between 1 and 1000")
    data = _read_asset(pdf)
    if not data.startswith(b"%PDF-") or hashlib.sha256(data).hexdigest() != expected_sha:
        raise ValueError("PDF bytes do not match the reviewed document checksum")
    options = ["-f", str(page), "-l", str(page)]
    listing = _command(["pdfimages", *options, "-list", str(pdf)]).decode()
    candidates = []
    for line in listing.splitlines()[2:]:
        cells = line.split()
        if len(cells) >= 5 and cells[2] == "image":
            candidates.append(
                {"index": int(cells[1]), "width": int(cells[3]), "height": int(cells[4])}
            )
    result = {"page": page, "pdf_sha256": expected_sha, "candidates": candidates}
    if index is not None:
        if not any(item["index"] == index for item in candidates):
            raise ValueError("Select a native image index from the page inspection")
        if out_dir is None:
            raise ValueError("Provide --out-dir to save a reviewed image")
        with TemporaryDirectory() as temp:
            prefix = Path(temp) / "image"
            _command(["pdfimages", *options, "-png", str(pdf), str(prefix)])
            image = _read_asset(Path(f"{prefix}-{index:03}.png"))
            result["selected"] = {
                **_save_bytes(out_dir, image, "png"),
                "index": index,
                "status": "review_required",
            }
    return result
