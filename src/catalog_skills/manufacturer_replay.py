"""Replay manufacturer order-code recipes against a captured catalog bundle."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZipFile

from .manufacturer_orders import (
    RECIPES,
    STOREFRONT_HASH,
    anp_index,
    evergreen_product_number,
    exact_elite_model,
    maxilume_catalog_number,
    maxilume_stock_rows,
    normalized_url,
    recover_anp,
    recover_evergreen,
)


def archive_rows(archive, name):
    with archive.open(f"{name}.jsonl") as stream:
        yield from map(json.loads, stream)


def storefront_identifiers(products):
    groups = defaultdict(list)
    for key, product in products.items():
        code = product.get("sku") or ""
        if product["manufacturer_name"] == RECIPES[
            "maxilume"
        ].manufacturer and STOREFRONT_HASH.fullmatch(code):
            groups[code.casefold().split("-", 1)[0]].append((key, product, code))
    return {
        key: {
            "source_key": key,
            "source_url": product["product_url"],
            "observed_value": code,
            "recipe": "maxilume",
            "reason": "shared_storefront_hash_with_duplicate_suffix",
        }
        for group in groups.values()
        if len(group) > 1
        for key, product, code in group
    }


def existing_orders(products, children, storefront):
    owners = defaultdict(set)
    covered = set()
    for key, product in products.items():
        for field in ("sku", "factory_part_number"):
            if field == "sku" and key in storefront:
                continue
            if code := product.get(field):
                owners[product["manufacturer_name"], code.casefold()].add(key)
                covered.add(key)
    for child in children:
        key = child["parent_source_key"]
        if key in products and (code := child.get("sku")):
            owners[child["manufacturer_name"], code.casefold()].add(key)
            covered.add(key)
    return owners, covered


def load_documents(archive, products):
    owners = defaultdict(set)
    attached = defaultdict(list)
    for doc in archive_rows(archive, "documents"):
        digest = doc.get("sha256")
        if not digest or not (doc.get("file") or "").endswith(".pdf"):
            continue
        key = doc["source_key"]
        owners[digest].add(key)
        if key in products:
            attached[key].append(doc)
    documents = {
        key: [doc for doc in docs if owners[doc["sha256"]] == {key}]
        for key, docs in attached.items()
    }
    digests = {doc["sha256"] for docs in documents.values() for doc in docs}
    pages, text_types = {}, {}
    for row in archive_rows(archive, "document-full-text"):
        if row["sha256"] in digests and row["status"] in {"text", "ocr_text"}:
            first = row["extracted_text"].split("\f", 1)[0]
            pages[row["sha256"]] = first.splitlines()
            text_types[row["sha256"]] = row["status"]
    return documents, pages, text_types, set(attached)


def snapshot(directory, product, *, prefix="", suffix=".html"):
    slug = urlsplit(product["product_url"]).path.rstrip("/").rsplit("/", 1)[-1]
    if directory is None or slug in {"", ".", ".."}:
        return None
    source = directory / f"{prefix}{slug}{suffix}"
    return source if source.is_file() else None


def recover(recipe, product, docs, pages, anp_cards, elite_parts, html_root):
    if recipe.key == "anp":
        return recover_anp(product, docs, pages, anp_cards)
    if recipe.key == "evergreen":
        hits = recover_evergreen(product, docs, pages)
        if path := snapshot(html_root, product, prefix="evergreen-", suffix="-source.html"):
            html = path.read_bytes()
            for row in evergreen_product_number(product, html, docs, pages):
                hits.append(
                    {
                        **row,
                        "source_html_file": path.name,
                        "source_html_sha256": hashlib.sha256(html).hexdigest(),
                    }
                )
        return hits
    if recipe.key == "elite-hospitality":
        return exact_elite_model(product, elite_parts.get(product.get("model_number")), docs, pages)
    hits = maxilume_catalog_number(product, docs, pages)
    if path := snapshot(html_root, product):
        hits.extend(
            {
                **row,
                "source_html_file": path.name,
            }
            for row in maxilume_stock_rows(product, path.read_bytes(), docs)
        )
    return hits


def replay(archive_path, selected, anp_cards, elite_parts, snapshots=None):
    snapshots = snapshots or {}
    recipes = {RECIPES[k].manufacturer: RECIPES[k] for k in selected}
    with ZipFile(archive_path) as archive:
        products = {}
        excluded = Counter()
        url_owners = defaultdict(set)
        for row in archive_rows(archive, "products"):
            if row["dataset"] != "houston":
                continue
            if row.get("product_url"):
                url_owners[normalized_url(row["product_url"])].add(row["source_key"])
            if row["manufacturer_name"] not in recipes:
                continue
            recipe = recipes[row["manufacturer_name"]]
            if recipe.matches(row):
                products[row["source_key"]] = row
            else:
                excluded[recipe.key] += 1
        storefront = storefront_identifiers(products)
        prior_owners, covered = existing_orders(
            products, archive_rows(archive, "variant-products"), storefront
        )
        docs, pages, text_types, attached = load_documents(archive, products)
    summaries = {key: Counter() for key in selected}
    candidates = defaultdict(list)
    identities, held = [], []
    unmatched = []
    for key, product in products.items():
        recipe = recipes[product["manufacturer_name"]]
        stats = summaries[recipe.key]
        stats["source_records"] += 1
        if key not in covered:
            stats["unresolved_before"] += 1
        if len(url_owners[normalized_url(product["product_url"])]) != 1:
            stats["shared_product_urls_held"] += 1
            if key not in covered:
                unmatched.append(
                    {
                        "source_key": key,
                        "recipe": recipe.key,
                        "reason": "shared_product_url",
                    }
                )
            continue
        attachments = docs.get(key, [])
        hits = recover(
            recipe, product, attachments, pages, anp_cards, elite_parts, snapshots.get(recipe.key)
        )
        usable = []
        for row in hits:
            row = {**row, "recipe": recipe.key, "recipe_version": recipe.version}
            if row["scope"] == "catalog_identity":
                stats["catalog_identities"] += 1
                identities.append(row)
            else:
                usable.append(row)
                identity = (recipe.manufacturer, row["code"].casefold())
                candidates[identity].append(row)
        if not usable and key not in covered:
            reason = "no_verified_order_evidence"
            if not attachments:
                reason = "shared_sheet_only" if key in attached else "no_saved_pdf"
            unmatched.append({"source_key": key, "recipe": recipe.key, "reason": reason})

    accepted = []
    newly_covered = defaultdict(set)
    for identity, rows in sorted(candidates.items()):
        keys = {row["source_key"] for row in rows}
        stats = summaries[rows[0]["recipe"]]
        owners = prior_owners.get(identity, set())
        if len(keys | owners) != 1:
            stats["conflicting_codes"] += 1
            held.extend({**row, "reason": "multiple_product_owners"} for row in rows)
            continue
        row = next((row for row in rows if row["method"] == "publisher_order_list"), rows[0])
        if owners:
            stats["replayed_existing_codes"] += 1
            continue
        key = row["source_key"]
        product = products[key]
        if text_types.get(row.get("source_sha256")) == "ocr_text":
            stats["ocr_candidates_held"] += 1
            held.append({**row, "reason": "ocr_only_requires_independent_order_evidence"})
            continue
        if row["scope"] == "product" and key in covered:
            stats["conflicting_codes"] += 1
            held.append({**row, "reason": "different_existing_product_order_code"})
            continue
        stats["new_verified_codes"] += 1
        accepted.append(row)
        if key not in covered:
            newly_covered[row["recipe"]].add(key)
    for key in selected:
        summaries[key]["newly_resolved_records"] = len(newly_covered[key])
        summaries[key]["unresolved_after"] = summaries[key]["unresolved_before"] - len(
            newly_covered[key]
        )
        summaries[key]["excluded_wrong_origin"] = excluded[key]
    if "maxilume" in summaries:
        summaries["maxilume"]["storefront_identifiers_held"] = len(storefront)
    return {
        "recipes": summaries,
        "verified": accepted,
        "held": held,
        "unmatched": unmatched,
        "catalog-identities": identities,
        "storefront-identifiers": list(storefront.values()),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--recipe", action="append", choices=RECIPES)
    parser.add_argument("--anp-index", type=Path)
    parser.add_argument("--elite-parts", type=Path)
    parser.add_argument("--evergreen-html", type=Path)
    parser.add_argument("--maxilume-html", type=Path)
    args = parser.parse_args(argv)
    selected = args.recipe or list(RECIPES)
    if "anp" in selected and not args.anp_index:
        parser.error("the ANP recipe requires a saved --anp-index")
    if "elite-hospitality" in selected and not args.elite_parts:
        parser.error("the Elite Hospitality recipe requires saved --elite-parts")
    cards = anp_index(args.anp_index.read_bytes()) if args.anp_index else {}
    parts = {}
    if args.elite_parts:
        with args.elite_parts.open(encoding="utf-8") as stream:
            parts = {row["code"]: row for row in map(json.loads, stream)}
    result = replay(
        args.archive,
        selected,
        cards,
        parts,
        {"evergreen": args.evergreen_html, "maxilume": args.maxilume_html},
    )
    args.run_dir.mkdir(parents=True, exist_ok=True)
    for name in ("verified", "held", "unmatched", "catalog-identities", "storefront-identifiers"):
        with (args.run_dir / f"{name}.jsonl").open("w", encoding="utf-8") as stream:
            for row in result[name]:
                print(json.dumps(row, ensure_ascii=False), file=stream)
    summary = json.dumps(result["recipes"], indent=2)
    inputs = {
        "recipe_versions": {key: RECIPES[key].version for key in selected},
        "archive": str(args.archive),
        "sources": {
            str(path): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (args.anp_index, args.elite_parts)
            if path
        },
    }
    (args.run_dir / "inputs.json").write_text(json.dumps(inputs, indent=2) + "\n", encoding="utf-8")
    (args.run_dir / "summary.json").write_text(summary + "\n", encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
