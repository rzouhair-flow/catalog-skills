"""Match catalog configurations against a scoped, read-only tenant export."""

from collections import defaultdict

from .import_readiness import order_code

_FACTORY_SOURCES = {"factory_quote", "manufacturer_po", "factory_acknowledgment"}


def _text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Expected nonempty text")
    return value.strip()


def _configuration(row):
    options = row["options"]
    if not isinstance(options, dict) or not options:
        raise ValueError("Expected a nonempty configuration")
    normalized = {_text(key).casefold(): _text(value).casefold() for key, value in options.items()}
    if len(normalized) != len(options):
        raise ValueError("Duplicate option names")
    return (
        _text(row["manufacturer"]).casefold(),
        _text(row["model"]).casefold(),
        tuple(sorted(normalized.items())),
    )


def match_tenant_orders(candidates, lines, tenant_id):
    """Return one review result per configuration, retaining minimal line evidence."""
    tenant_id = _text(tenant_id)
    evidence = defaultdict(lambda: defaultdict(set))
    for line in lines:
        if _text(line["tenant_id"]) != tenant_id:
            raise ValueError("Export contains a line outside the requested tenant")
        source_type = line["source_type"]
        if source_type not in _FACTORY_SOURCES:
            continue
        code = order_code(line.get("manufacturer_part_number"))
        if code:
            evidence[_configuration(line)][code].add((_text(line["line_id"]), source_type))

    results = []
    seen = set()
    for candidate in candidates:
        key = _text(candidate["source_key"])
        if key in seen:
            raise ValueError("Duplicate source key")
        seen.add(key)
        matches = evidence.get(_configuration(candidate), {})
        if not matches:
            status = "no_exact_match"
            next_action = "Check a current manufacturer configurator or request a factory quote."
        elif len(matches) > 1:
            status = "conflicting_codes"
            next_action = "Review the cited lines for product revisions or source errors."
        else:
            status = "matched"
            next_action = "Verify catalog ownership, spec sheet, and image before import."
        results.append(
            {
                "source_key": key,
                "status": status,
                "next_action": next_action,
                "evidence": [
                    {
                        "tenant_id": tenant_id,
                        "line_id": line_id,
                        "source_type": source_type,
                        "code": code,
                    }
                    for code, sources in sorted(matches.items())
                    for line_id, source_type in sorted(sources)
                ],
            }
        )
    return results
