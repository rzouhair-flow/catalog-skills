"""Deterministic pre-submit validators mirroring Catalog's server rules."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import urlsplit

_EC_RE = re.compile(r"\b(EC\d{6})\b")
_EF_LINE_RE = re.compile(
    r"^(EF\d{6})\s+\(([ANRL])\)\s+(.+?)(?:\s+\[ETIM unit:\s*([^\]]+)\])?\s*$"
)
_EV_CODE_RE = re.compile(r"\b(EV\d{6})\b")
_NUM_RE = re.compile(r"-?\d+(?:[.,]\d+)?")
_BARE_SKU_RE = re.compile(r"^[A-Z0-9][A-Z0-9._/\-]{1,32}$")
_FIRECRAWL_RE = re.compile(
    r"(?:^\s*strategy\s*:\s*['\"]?(?:static|spa)['\"]?\b"
    r"|\bfirecrawl_map\b|\bctx\.render\b|\bfirecrawl\b)",
    re.IGNORECASE | re.MULTILINE,
)
_NUMERIC_ID_RE = re.compile(r"^\d{3,}$")
_STRICT_UNITS = frozenset({
    "mm", "cm", "m", "in", "ft", "g", "kg", "lb", "oz",
    "°c", "°f", "c", "f", "k", "l", "ml", "gal", "bar", "psi", "pa", "kpa", "m2", "mm2",
})
_VALID_PAGE_KINDS = frozenset({
    "product", "family", "listing", "category", "document", "not_found", "blocked", "other",
})
_VALID_SHEET_VERDICTS = frozenset({"matches", "general", "wrong"})


@dataclass(frozen=True)
class FeatureSpec:
    feature_id: str
    feature_type: str
    description: str
    etim_unit: str | None = None
    allowed_codes: frozenset[str] = field(default_factory=frozenset)
    truncated: bool = False


@dataclass
class ValidationResult:
    ok: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    valid_count: int = 0
    invalid_count: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "valid_count": self.valid_count,
            "invalid_count": self.invalid_count,
            "errors": self.errors,
            "warnings": self.warnings,
        }


def _squash(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "")).strip().casefold()


def _numbers_in(text: str) -> list[float]:
    """Extract numeric values, keeping positive values for hyphenated ratings like 120-230-277V."""
    out: list[float] = []
    source = text or ""
    for match in _NUM_RE.finditer(source):
        raw = match.group(0).replace(",", ".")
        try:
            val = float(raw)
        except ValueError:
            continue
        out.append(val)
        if val < 0 and match.start() > 0 and source[match.start() - 1].isalnum():
            out.append(abs(val))
    return out


def _number_in_quote(value: float, quote: str) -> bool:
    for candidate in _numbers_in(quote):
        if math.isclose(candidate, value, rel_tol=1e-4, abs_tol=1e-6):
            return True
    return False


def _is_bare_sku_cluster(cluster: dict[str, Any]) -> bool:
    samples = cluster.get("samples") or cluster.get("sample_products") or []
    if not samples:
        return False
    bare = 0
    for item in samples:
        text = item.get("name", "") if isinstance(item, dict) else str(item)
        cleaned = text.strip()
        if cleaned and _BARE_SKU_RE.match(cleaned):
            bare += 1
    return bare == len(samples)


def parse_features_text(features_text: str) -> dict[str, FeatureSpec]:
    """Parse Catalog's compact `features_text(...)` block into structured specs."""
    specs: dict[str, FeatureSpec] = {}
    current_id: str | None = None
    for raw_line in (features_text or "").splitlines():
        match = _EF_LINE_RE.match(raw_line.strip())
        if match:
            fid, ftype, desc, unit = match.groups()
            specs[fid] = FeatureSpec(
                feature_id=fid,
                feature_type=ftype,
                description=desc.strip(),
                etim_unit=unit.strip() if unit else None,
            )
            current_id = fid
        elif current_id and raw_line.lstrip().startswith("allowed:"):
            spec = specs[current_id]
            codes = frozenset(_EV_CODE_RE.findall(raw_line))
            truncated = ("not shown" in raw_line) or ("(+" in raw_line and "more)" in raw_line)
            specs[current_id] = FeatureSpec(
                feature_id=spec.feature_id,
                feature_type=spec.feature_type,
                description=spec.description,
                etim_unit=spec.etim_unit,
                allowed_codes=spec.allowed_codes | codes,
                truncated=spec.truncated or truncated,
            )
    return specs


def _extract_candidate_codes(cluster: dict[str, Any]) -> set[str]:
    codes: set[str] = set()
    for cand in cluster.get("candidates") or []:
        if isinstance(cand, dict) and cand.get("class_id"):
            codes.add(str(cand["class_id"]).strip().upper())
        else:
            match = _EC_RE.search(str(cand))
            if match:
                codes.add(match.group(1).upper())
    return codes


_EC_CODE_RE = re.compile(r"EC\d{6}", re.IGNORECASE)


def normalize_class_ids(proposal: dict[str, Any]) -> None:
    """Models often echo the whole candidate line; keep only its `EC######` code."""
    for d in proposal.get("decisions") or []:
        if isinstance(d, dict) and isinstance(d.get("class_id"), str):
            m = _EC_CODE_RE.search(d["class_id"])
            if m:
                d["class_id"] = m.group(0).upper()


def salvage_etim_classify(unit: dict[str, Any], proposal: dict[str, Any]) -> dict[str, Any]:
    """Abstain on out-of-candidate picks and clamp bare-SKU confidence, keeping the rest.

    Mirrors Catalog dropping bad decisions per cluster instead of failing the unit.
    """
    clusters = {int(c["cluster_id"]): c for c in unit.get("clusters") or []}
    fixed: list[Any] = []
    for item in proposal.get("decisions") or []:
        cluster = clusters.get(item.get("cluster_id")) if isinstance(item, dict) else None
        if cluster is None:
            fixed.append(item)
            continue
        item = dict(item)
        class_id = item.get("class_id")
        if class_id is not None:
            if str(class_id).strip().upper() not in _extract_candidate_codes(cluster):
                item["what_it_is"] = item.get("what_it_is") or item.get("rationale") or ""
                item["rationale"] = f"Abstained: {class_id} was not a served candidate."
                item["class_id"] = None
            elif _is_bare_sku_cluster(cluster) and float(item.get("confidence") or 0) > 0.6:
                item["confidence"] = 0.6
        fixed.append(item)
    return {**proposal, "decisions": fixed}


def validate_etim_classify(unit: dict[str, Any], proposal: dict[str, Any]) -> ValidationResult:
    """Validate an ETIM `classify` submission locally before POST."""
    errors: list[str] = []
    warnings: list[str] = []
    decisions = proposal.get("decisions")
    if not isinstance(decisions, list):
        return ValidationResult(ok=False, errors=["result.decisions must be a list"])

    clusters_by_id: dict[int, dict[str, Any]] = {}
    candidates_by_id: dict[int, set[str]] = {}
    for cluster in unit.get("clusters") or []:
        cid = int(cluster["cluster_id"])
        clusters_by_id[cid] = cluster
        candidates_by_id[cid] = _extract_candidate_codes(cluster)

    seen: set[int] = set()
    valid = invalid = 0
    for idx, item in enumerate(decisions):
        if not isinstance(item, dict):
            errors.append(f"decisions[{idx}]: must be an object")
            invalid += 1
            continue
        raw_cid = item.get("cluster_id")
        if not isinstance(raw_cid, int) or isinstance(raw_cid, bool):
            errors.append(f"decisions[{idx}]: cluster_id must be an integer")
            invalid += 1
            continue
        if raw_cid not in clusters_by_id:
            errors.append(f"cluster {raw_cid}: not served in this unit")
            invalid += 1
            continue
        if raw_cid in seen:
            errors.append(f"cluster {raw_cid}: duplicate decision")
            invalid += 1
            continue
        seen.add(raw_cid)

        item_errors: list[str] = []
        class_id = item.get("class_id")
        if class_id is not None:
            norm_class = str(class_id).strip().upper()
            if norm_class not in candidates_by_id[raw_cid]:
                item_errors.append(
                    f"cluster {raw_cid}: class_id {norm_class!r} not in served candidates"
                )
        conf = item.get("confidence")
        if not isinstance(conf, (int, float)) or isinstance(conf, bool) or not (0.0 <= conf <= 1.0):
            item_errors.append(f"cluster {raw_cid}: confidence must be a number in [0, 1]")
        elif class_id is not None and _is_bare_sku_cluster(clusters_by_id[raw_cid]) and conf > 0.6:
            item_errors.append(
                f"cluster {raw_cid}: bare-SKU cluster confidence {conf} exceeds 0.6 cap"
            )
        rationale = str(item.get("rationale") or "").strip()
        if not rationale:
            item_errors.append(f"cluster {raw_cid}: rationale is required")
        if class_id is None and not str(item.get("what_it_is") or "").strip():
            warnings.append(f"cluster {raw_cid}: null class_id has no what_it_is retrieval hint")

        if item_errors:
            errors.extend(item_errors)
            invalid += 1
        else:
            valid += 1

    missing = sorted(set(clusters_by_id) - seen)
    if missing:
        warnings.append(f"Unanswered clusters left for requeue: {missing}")
    return ValidationResult(
        ok=not errors,
        errors=errors,
        warnings=warnings,
        valid_count=valid,
        invalid_count=invalid,
    )


def validate_etim_mapping(unit: dict[str, Any], proposal: dict[str, Any]) -> ValidationResult:
    """Validate an ETIM `mapping` submission locally before POST."""
    errors: list[str] = []
    warnings: list[str] = []
    decisions = proposal.get("decisions")
    if not isinstance(decisions, list):
        return ValidationResult(ok=False, errors=["result.decisions must be a list"])

    served_keys = {
        str(k["source_key"]): k
        for k in (unit.get("keys") or [])
        if isinstance(k, dict) and "source_key" in k
    }
    features = parse_features_text(str(unit.get("features") or ""))

    seen_keys: set[str] = set()
    taken_features: dict[str, str] = {}
    valid = invalid = 0
    for idx, item in enumerate(decisions):
        if not isinstance(item, dict):
            errors.append(f"decisions[{idx}]: must be an object")
            invalid += 1
            continue
        source_key = item.get("source_key")
        if not isinstance(source_key, str) or source_key not in served_keys:
            errors.append(
                f"decisions[{idx}]: source_key {source_key!r} does not match any served key exactly"
            )
            invalid += 1
            continue
        if source_key in seen_keys:
            errors.append(f"key {source_key!r}: duplicate decision")
            invalid += 1
            continue
        seen_keys.add(source_key)

        item_errors: list[str] = []
        rationale = str(item.get("rationale") or "").strip()
        if not rationale:
            item_errors.append(f"key {source_key!r}: rationale is required")

        feature_id = item.get("feature_id")
        if feature_id is None:
            if item_errors:
                errors.extend(item_errors)
                invalid += 1
            else:
                valid += 1
            continue

        fid = str(feature_id).strip().upper()
        spec = features.get(fid)
        if spec is None:
            item_errors.append(f"key {source_key!r}: feature_id {fid!r} not in served class")
        else:
            if fid in taken_features:
                item_errors.append(
                    f"key {source_key!r}: {fid} already mapped from {taken_features[fid]!r}"
                )
            else:
                taken_features[fid] = source_key

            conf = item.get("confidence")
            if not isinstance(conf, (int, float)) or isinstance(conf, bool) or conf < 0.8:
                item_errors.append(f"key {source_key!r}: confidence {conf!r} is below 0.8 minimum")

            if spec.feature_type in {"N", "R"} and spec.etim_unit:
                unit_in = item.get("unit_in")
                if spec.etim_unit.casefold() in _STRICT_UNITS and not str(unit_in or "").strip():
                    item_errors.append(
                        f"key {source_key!r}: strict-dimension feature {fid} requires unit_in"
                    )

            if spec.feature_type == "A":
                vals = item.get("values")
                if not isinstance(vals, list) or not vals:
                    item_errors.append(f"key {source_key!r}: coded feature {fid} requires values")
                else:
                    for v_idx, v_entry in enumerate(vals):
                        if not isinstance(v_entry, dict):
                            item_errors.append(f"key {source_key!r}: values[{v_idx}] not object")
                            continue
                        code = v_entry.get("value_code")
                        if code is None:
                            continue
                        norm_code = str(code).strip().upper()
                        if not _EV_CODE_RE.fullmatch(norm_code):
                            item_errors.append(
                                f"key {source_key!r}: invalid EV code {norm_code!r}"
                            )
                        elif (
                            spec.allowed_codes
                            and not spec.truncated
                            and norm_code not in spec.allowed_codes
                        ):
                            item_errors.append(
                                f"key {source_key!r}: {norm_code} not in allowed codes for {fid}"
                            )

        if item_errors:
            errors.extend(item_errors)
            invalid += 1
        else:
            valid += 1

    return ValidationResult(
        ok=not errors,
        errors=errors,
        warnings=warnings,
        valid_count=valid,
        invalid_count=invalid,
    )


def _validate_value_item(
    item: Any,
    label: str,
    features: dict[str, FeatureSpec],
    squashed_text: str,
) -> list[str]:
    if not isinstance(item, dict):
        return [f"{label}: value entry must be an object"]
    errs: list[str] = []
    fid = str(item.get("feature_id") or "").strip().upper()
    spec = features.get(fid)
    if spec is None:
        errs.append(f"{label}: feature_id {fid!r} not in served features")
        return errs
    quote = str(item.get("quote") or "").strip()
    if not quote:
        errs.append(f"{label} ({fid}): quote is required")
    elif _squash(quote) not in squashed_text:
        errs.append(f"{label} ({fid}): quote {quote[:60]!r} not found verbatim in sheet text")

    if spec.feature_type == "A":
        code = str(item.get("value_code") or "").strip().upper()
        if not _EV_CODE_RE.fullmatch(code):
            errs.append(f"{label} ({fid}): type A requires EV code, got {code!r}")
        elif spec.allowed_codes and not spec.truncated and code not in spec.allowed_codes:
            errs.append(f"{label} ({fid}): {code} not in allowed codes")
    elif spec.feature_type in {"N", "R"}:
        num = item.get("number")
        if not isinstance(num, (int, float)) or isinstance(num, bool):
            errs.append(f"{label} ({fid}): type {spec.feature_type} requires numeric 'number'")
        elif quote and not _number_in_quote(float(num), quote):
            errs.append(f"{label} ({fid}): number {num} does not appear in quote {quote[:60]!r}")
        if spec.feature_type == "R" and item.get("number_max") is not None:
            num_max = item["number_max"]
            if not isinstance(num_max, (int, float)) or isinstance(num_max, bool):
                errs.append(f"{label} ({fid}): number_max must be numeric")
            elif isinstance(num, (int, float)) and num_max < num:
                errs.append(f"{label} ({fid}): number_max {num_max} < number {num}")
            elif quote and not _number_in_quote(float(num_max), quote):
                errs.append(f"{label} ({fid}): number_max {num_max} not in quote")
    elif spec.feature_type == "L" and not isinstance(item.get("boolean"), bool):
        errs.append(f"{label} ({fid}): type L requires boolean field")
    return errs


def _validate_single_sheet(
    sheet_obj: dict[str, Any],
    parts_list: list[dict[str, Any]],
    answer: dict[str, Any],
    features: dict[str, FeatureSpec],
    prefix: str,
) -> tuple[list[str], int, int]:
    errors: list[str] = []
    valid = invalid = 0
    check = answer.get("sheet_check")
    if not isinstance(check, dict) or check.get("verdict") not in _VALID_SHEET_VERDICTS:
        errors.append(f"{prefix}sheet_check.verdict must be one of {sorted(_VALID_SHEET_VERDICTS)}")
    elif not str(check.get("evidence") or "").strip():
        errors.append(f"{prefix}sheet_check.evidence is required")

    squashed_text = _squash(str(sheet_obj.get("text") or ""))
    valid_parts = {
        str(p.get("part_number")).strip().casefold()
        for p in parts_list
        if isinstance(p, dict) and p.get("part_number") and not p.get("rider")
    }

    common = answer.get("common")
    if not isinstance(common, list):
        errors.append(f"{prefix}common must be a list")
    else:
        for idx, item in enumerate(common):
            errs = _validate_value_item(item, f"{prefix}common[{idx}]", features, squashed_text)
            if errs:
                errors.extend(errs)
                invalid += 1
            else:
                valid += 1

    parts_ans = answer.get("parts")
    if not isinstance(parts_ans, list):
        errors.append(f"{prefix}parts must be a list")
    else:
        for p_idx, entry in enumerate(parts_ans):
            if not isinstance(entry, dict):
                errors.append(f"{prefix}parts[{p_idx}] must be an object")
                invalid += 1
                continue
            pn = str(entry.get("part_number") or "").strip()
            if valid_parts and pn.casefold() not in valid_parts:
                errors.append(f"{prefix}parts[{p_idx}]: {pn!r} is not a served non-rider part")
                invalid += 1
                continue
            feats = entry.get("features")
            if not isinstance(feats, list):
                errors.append(f"{prefix}parts[{p_idx}].features must be a list")
                invalid += 1
                continue
            for f_idx, f_item in enumerate(feats):
                errs = _validate_value_item(
                    f_item, f"{prefix}parts[{pn}][{f_idx}]", features, squashed_text
                )
                if errs:
                    errors.extend(errs)
                    invalid += 1
                else:
                    valid += 1
    return errors, valid, invalid


def validate_etim_sheet(unit: dict[str, Any], proposal: dict[str, Any]) -> ValidationResult:
    """Validate single `sheet` or batched `sheets` ETIM submissions locally."""
    features = parse_features_text(str(unit.get("features") or ""))
    kind = str((unit.get("unit") or {}).get("kind") or "sheet")
    errors: list[str] = []
    valid = invalid = 0

    if kind == "sheets" or "sheets" in unit:
        served_sheets = {
            int(s["document_id"]): s
            for s in (unit.get("sheets") or [])
            if isinstance(s, dict) and "document_id" in s
        }
        submitted = proposal.get("sheets")
        if not isinstance(submitted, list):
            return ValidationResult(ok=False, errors=["result.sheets must be a list"])
        for idx, entry in enumerate(submitted):
            if not isinstance(entry, dict) or not isinstance(entry.get("document_id"), int):
                errors.append(f"sheets[{idx}]: document_id integer required")
                invalid += 1
                continue
            doc_id = entry["document_id"]
            if doc_id not in served_sheets:
                errors.append(f"sheets[{idx}]: document_id {doc_id} not in served unit")
                invalid += 1
                continue
            sheet_obj = served_sheets[doc_id]
            s_errs, s_val, s_inv = _validate_single_sheet(
                sheet_obj,
                list(sheet_obj.get("parts") or []),
                entry,
                features,
                prefix=f"sheet[{doc_id}].",
            )
            errors.extend(s_errs)
            valid += s_val
            invalid += s_inv
    else:
        s_errs, s_val, s_inv = _validate_single_sheet(
            dict(unit.get("sheet") or {}),
            list(unit.get("parts") or []),
            proposal,
            features,
            prefix="",
        )
        errors.extend(s_errs)
        valid += s_val
        invalid += s_inv

    return ValidationResult(ok=not errors, errors=errors, valid_count=valid, invalid_count=invalid)


def validate_catalog_audit(job: dict[str, Any], proposal: dict[str, Any]) -> ValidationResult:
    """Validate a blind `catalog-audit` submission locally before POST."""
    errors: list[str] = []
    warnings: list[str] = []
    if not str(proposal.get("summary") or "").strip():
        errors.append("summary is required")
    obs = proposal.get("observations")
    if not isinstance(obs, list) or not obs:
        errors.append("observations must be a non-empty list")
        return ValidationResult(ok=False, errors=errors)

    payload = (job.get("item") or {}).get("payload") or {}
    served_refs = {
        str(entry["ref"])
        for entry in (payload.get("sample") or [])
        if isinstance(entry, dict) and entry.get("ref") is not None
    }
    valid = invalid = 0
    seen_refs: set[str] = set()
    for idx, entry in enumerate(obs):
        if not isinstance(entry, dict):
            errors.append(f"observations[{idx}]: must be an object")
            invalid += 1
            continue
        item_errs: list[str] = []
        ref = str(entry.get("ref") or "").strip()
        if served_refs and ref not in served_refs:
            item_errs.append(f"observations[{idx}]: ref {ref!r} not in served payload.sample")
        if ref:
            seen_refs.add(ref)
        if not isinstance(entry.get("fetched"), bool):
            item_errs.append(f"observations[{idx}]: fetched must be boolean")
        kind = entry.get("page_kind")
        if kind not in _VALID_PAGE_KINDS:
            item_errs.append(
                f"observations[{idx}]: page_kind {kind!r} not in {sorted(_VALID_PAGE_KINDS)}"
            )
        if not isinstance(entry.get("part_numbers"), list):
            item_errs.append(f"observations[{idx}]: part_numbers must be a list")
        if not isinstance(entry.get("has_image"), bool):
            item_errs.append(f"observations[{idx}]: has_image must be boolean")
        if item_errs:
            errors.extend(item_errs)
            invalid += 1
        else:
            valid += 1

    missing = sorted(served_refs - seen_refs)
    if missing:
        warnings.append(f"Unreported sample refs: {missing}")
    return ValidationResult(
        ok=not errors,
        errors=errors,
        warnings=warnings,
        valid_count=valid,
        invalid_count=invalid,
    )


def validate_recon_config(config_yaml: str) -> ValidationResult:
    """Reject any recon config that spends Firecrawl credits."""
    errors: list[str] = []
    text = (config_yaml or "").strip()
    if not text:
        return ValidationResult(ok=False, errors=["config_yaml is empty"])
    for match in _FIRECRAWL_RE.finditer(text):
        errors.append(
            f"Paid Firecrawl strategy/feature forbidden in free recon: {match.group(0).strip()!r}"
        )
    return ValidationResult(
        ok=not errors,
        errors=errors,
        valid_count=0 if errors else 1,
        invalid_count=len(errors),
    )


def check_pilot_sample(sample_rows: list[dict[str, Any]], *, min_rows: int = 1) -> ValidationResult:
    """Detect broken pilot scrapes before approving recon (collisions & nVent shape)."""
    errors: list[str] = []
    warnings: list[str] = []
    if len(sample_rows) < min_rows:
        return ValidationResult(
            ok=False,
            errors=[f"Pilot returned {len(sample_rows)} products (expected >= {min_rows})"],
        )

    skus: list[str] = []
    names: list[str] = []
    images: list[str] = []
    specs: list[str] = []
    bad_urls = 0
    numeric_skus = 0
    for row in sample_rows:
        sku = str(row.get("sku") or row.get("part_number") or "").strip()
        if sku:
            skus.append(sku)
            if _NUMERIC_ID_RE.match(sku):
                numeric_skus += 1
        name = str(row.get("name") or row.get("product_name") or "").strip()
        if name:
            names.append(name)
        img = str(row.get("image_url") or "").strip()
        if img:
            images.append(img)
        spec = str(row.get("spec_sheet_url") or row.get("spec_url") or "").strip()
        if spec:
            specs.append(spec)
        prod_url = str(row.get("product_url") or row.get("url") or "").strip()
        if prod_url and urlsplit(prod_url).hostname == "example.com":
            bad_urls += 1

    total = len(sample_rows)
    if bad_urls:
        errors.append(f"Pilot contains {bad_urls} fabricated example.com URL(s)")
    if not skus:
        errors.append("Pilot stored zero SKUs/part numbers")
    elif total >= 5 and numeric_skus == len(skus):
        warnings.append("All SKUs are purely numeric; verify they are not CMS page/term IDs")

    if total >= 5:
        if names:
            top_name, count = Counter(names).most_common(1)[0]
            if count / total >= 0.8:
                errors.append(
                    f"Name collision: {top_name!r} repeats on {count}/{total} products"
                )
        if images:
            top_img, count = Counter(images).most_common(1)[0]
            if count / total >= 0.8:
                errors.append(
                    f"Image collision: {top_img!r} repeats on {count}/{total} rows (likely logo)"
                )
        if specs:
            top_spec, count = Counter(specs).most_common(1)[0]
            if count / total >= 0.8:
                errors.append(
                    f"Spec-sheet collision: {top_spec!r} repeats on {count}/{total} products"
                )
        if not images and not specs:
            errors.append(
                f"Empty nVent shape: {total} products with 0 image URLs and 0 spec-sheet URLs"
            )

    return ValidationResult(
        ok=not errors,
        errors=errors,
        warnings=warnings,
        valid_count=total if not errors else 0,
        invalid_count=len(errors),
    )
