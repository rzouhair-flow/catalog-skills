"""Deterministic read-only ETIM taxonomy sync and Catalog-aligned local shortlist ranker."""

from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from .client import CatalogClient

DEFAULT_CANDIDATE_LIMIT = 25
_HEAD_NOUN_BOOST = 1.8
_INDUSTRY_BOOST = 1.4
_POOL_MULTIPLIER = 3
_HINT_CANDIDATES = 10

_TOKEN_RE = re.compile(r"[a-z0-9]+")
_STOPWORDS = frozenset([
    "a", "an", "and", "or", "the", "for", "with", "without", "of", "to", "in", "on", "at",
    "by", "from", "as", "is", "are", "be", "other", "others", "misc", "miscellaneous",
    "general", "type", "types", "kind", "accessory", "accessories", "system", "systems",
    "component", "components", "equipment", "material", "materials", "product", "products",
])
_SPELLING = {
    "moulded": "molded",
    "mould": "mold",
    "moulds": "molds",
    "moulding": "molding",
    "colour": "color",
    "colours": "colors",
    "coloured": "colored",
    "aluminium": "aluminum",
    "fibre": "fiber",
    "fibres": "fibers",
    "centre": "center",
    "grey": "gray",
}
INDUSTRY_GROUP_TOKENS: dict[str, frozenset[str]] = {
    "lighting": frozenset({"lighting", "luminaire", "luminaires", "lamp", "lamps"}),
    "electrical": frozenset({
        "electrical", "installation", "switch", "switching", "socket", "sockets",
        "distribution", "cable", "cables", "wires", "wiring", "circuit",
        "breakers", "fuses", "earthing", "conduit", "ducts", "board", "boards", "voltage",
    }),
    "datacom": frozenset({
        "communication", "data", "antenna", "satellite", "network", "telecom",
        "telecommunication", "technique",
    }),
    "hvac": frozenset({
        "air", "ventilation", "heating", "heaters", "boilers", "cooling", "heat",
        "climate", "flue", "pumps", "treatment",
    }),
    "plumbing": frozenset({
        "sanitary", "drainage", "sewage", "water", "pipe", "pipes", "taps", "valves",
    }),
    "utility": frozenset({
        "voltage", "energy", "distribution", "overhead", "transformer", "utility",
    }),
    "industrial": frozenset({
        "tools", "drive", "drives", "machine", "industrial", "pneumatic", "motor", "welding",
    }),
}

# Standard trade terms -> official ETIM descriptions (Catalog retrieval.py + electrical).
_CATALOG_TERMS: tuple[tuple[str, str], ...] = (
    (r"(?=.*\bnema\s+\d+-\d+r\b)(?=.*\breceptacles?\b)", "socket outlet"),
    (
        r"\b(?:duplex|straight[ -]blade|gfci|gfi)\s+(?:[a-z]+\s+){0,2}(?:outlets?|receptacles?)\b",
        "socket outlet",
    ),
    (
        r"\b(?:weatherproof cover|receptacle cover)s?\b",
        "cover for box/housing for surface mounting on the wall/ceiling",
    ),
    (
        r"\b(?:post[ -]?top|street\s*light|roadway|area\s*light|cobra\s*head|highway|parking)\b",
        "luminaire for streets and places",
    ),
    (r"\b(?:bollard)\b", "bollard luminaire"),
    (
        r"\b(?:downlight|recessed\s+(?:light|luminaire|can|trim)|track\s*(?:head|luminaire|light)|"
        r"flood\s*light|spotlight|spot\s*light|wall\s*washer)\b",
        "downlight/spot/floodlight",
    ),
    (
        r"\b(?:wall\s*pack|sconce|bulkhead|surface\s*mount.*luminaire|"
        r"ceiling.*luminaire|wall\s+mount.*luminaire|vanity|flush\s*mount)\b",
        "ceiling-/wall luminaire",
    ),
    (r"\b(?:pendant|suspended\s+luminaire|chandelier)\b", "pendant luminaire"),
    (r"\b(?:high[ -]?bay|low[ -]?bay)\b", "high bay luminaire"),
    (
        r"\b(?:batten|strip\s*light|wraparound|linear\s+led|fluorescent\s+light\s+fixture)\b",
        "batten luminaire",
    ),
    (r"\b(?:exit\s+sign|emergency\s+(?:light|luminaire))\b", "emergency luminaire"),
    (
        r"\b(?:under[ -]?cabinet|tape\s*light|light\s*ribbon|led\s+strip)\b",
        "light ribbon-/hose/-strip",
    ),
    (
        r"\b(?:conversion\s+kit|pendant\s+conversion|retrofit\s+kit)\b",
        "conversion set for luminaire",
    ),
    (r"\b(?:led\s+lamp|bulb|a19|par38|br30|t8\s+led|mr16)\b", "led-lamp/multi-led"),
    (r"\b(?:led\s+driver|power\s+supply.*led|ballast)\b", "led operating device"),
    (
        r"\b(?:occupancy\s+sensor|motion\s+sensor|presence\s+detector)\b",
        "movement sensor/presence detector complete",
    ),
    (r"\b(?:dimmer)\b", "dimmer"),
    (
        r"\b(?:miniature\s+fuse|glass\s+fuse|ceramic\s+fuse|5\s*x\s*20|6\.3\s*x\s*32)\b",
        "miniature fuse",
    ),
    (r"\b(?:fuse\s*holder|fuse\s*block)\b", "holder for miniature fuse"),
    (r"\b(?:emc|emi|rfi)\s*filter|mains\s*filter|line\s*filter\b", "mains filter"),
    (r"\b(?:power\s+entry|iec\s+(?:inlet|appliance|connector)|c14|c20)\b", "appliance inlet"),
    (r"\b(?:push[ -]?button|metal\s+line\s+switch)\b", "push button, complete"),
    (
        r"\b(?:miniature|subminiature)\s+toggle\s+switch|microswitch|snap[ -]?action\s+switch\b",
        "device built-in switch and -push button",
    ),
    (
        r"\b(?:circuit\s+breaker\s+for\s+equipment|thermal\s+circuit\s+breaker|\bcbe\b)\b",
        "circuit breaker for equipment (cbe)",
    ),
    (r"\b(?:ground(?:ing)?\s+clamp|bolted.*clamp.*pipe|earthing\s+clamp)\b", "earthing clamp"),
    (r"\b(?:fusion\s+splicer)\b", "splicing machine for fibre optic cable"),
    (
        r"\b(?:optical\s+power\s+meter|otdr|light\s+source.*fiber|fault\s+locator)\b",
        "optical fibre measuring instrument",
    ),
    (r"\b(?:fiber\s+optic\s+cable|adss|opgw|drop\s+cable)\b", "fibre optic cable"),
    (r"\b(?:butt|compression)\s+splices?\b", "crimp splices for copper conductor"),
    (r"\b(?:set[ -]?screw\s+(?:lug|terminal)|bolted\s+lugs?)\b", "screw cable lug"),
    (r"\b(?:condensate\s+pump)\b", "condensate pump"),
    (
        r"\b(?:firestop|intumescent|caulk|sealant|thread\s+sealant|pipe\s+dope|putty)\b",
        "sealing compound",
    ),
    (r"\b(?:line\s*set\s*cover|lineset\s*cover|slimduct)\b", "installation duct"),
    (r"\b(?:welding\s+rod|welding\s+electrode)\b", "welding electrode"),
    (
        r"\b(?:alkaline\s+battery|aa\s+battery|aaa\s+battery|9v\s+battery)\b",
        "standard battery (not rechargeable)",
    ),
    (r"\b(?:hose\s+coupling|clamp\s+coupling|female\s+coupling)\b", "hose coupling"),
    (
        r"(?=.*\b(?:hazardous|explosion[ -]?proof)\b)(?=.*\b(?:light|luminaire|bay|fixture)\b)",
        "explosion proof luminaire fixed mounting",
    ),
    (r"\b(?:dry[ -]type|\d+\s*kva).{0,45}\btransformers?\b", "distribution transformer"),
    (r"\b(?:conduit\s+bod(?:y|ies))\b", "form part for installation tubes"),
)

_IDENTITY_KEYS = frozenset({
    "type", "product type", "device type", "fixture type", "unit type",
    "catalog description", "mounting", "mounting type", "application",
    "applications", "feature", "function", "category",
})


def default_taxonomy_cache(start: Path | None = None) -> Path:
    origin = (start or Path(__file__)).resolve()
    for parent in (origin, *origin.parents):
        if (parent / ".agents" / "skills").is_dir():
            return parent / "_shared" / "etim-taxonomy.json"
    return Path.cwd() / "_shared" / "etim-taxonomy.json"


def _singular(token: str) -> str:
    if len(token) <= 4 or not token.endswith("s") or token.endswith(("ss", "us", "is")):
        return token
    if token.endswith(("ches", "shes", "xes", "sses")):
        return token[:-2]
    if token.endswith("ies"):
        return token[:-3] + "y"
    return token[:-1]


def tokenize(value: str) -> list[str]:
    return [
        _SPELLING.get(t, t)
        for t in _TOKEN_RE.findall((value or "").lower())
        if len(t) > 1 and t not in _STOPWORDS
    ]


def _query_tokens(value: str) -> list[str]:
    base = tokenize(value)
    extra = [s for s in (_singular(w) for w in base) if s not in base]
    return base + extra


def head_noun(description: str) -> str | None:
    tokens = tokenize(description)
    return tokens[-1] if tokens else None


def _infer_industry(product: dict[str, Any], default_industry: str | None) -> str | None:
    text = " ".join(
        str(product.get(k) or "")
        for k in ("manufacturer", "slug", "product_name", "category", "description")
    ).lower()
    if any(w in text for w in ("lighting", "luminaire", "genlyte", "rab ", "satco", "wac ")):
        return "lighting"
    if any(w in text for w in ("hvac", "condensate", "rectorseal", "air conditioning")):
        return "hvac"
    if any(w in text for w in ("fiber", "fibre", "telecom", "datacom", "belden", "afl")):
        return "datacom"
    return default_industry


def _normalize_taxonomy_row(row: dict[str, Any]) -> dict[str, Any] | None:
    cid = str(row.get("class_id") or row.get("id") or "").strip().upper()
    desc = str(row.get("description") or "").strip()
    if not cid or not desc:
        return None
    raw_syn = row.get("synonyms") or []
    if isinstance(raw_syn, str):
        try:
            raw_syn = json.loads(raw_syn)
        except ValueError:
            raw_syn = [raw_syn]
    synonyms = (
        [str(s).strip() for s in raw_syn if str(s).strip()] if isinstance(raw_syn, list) else []
    )
    group = str(row.get("group") or row.get("group_name") or "").strip()
    return {
        "class_id": cid,
        "description": desc,
        "synonyms": synonyms,
        "group_id": str(row.get("group_id") or "").strip(),
        "group": group,
    }


def _fetch_taxonomy_via_sql_helper(helper_path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    offset = 0
    page_size = 1000
    while True:
        sql = (
            "SELECT class_id, description, synonyms, group_id, group_name "
            "FROM example_taxonomy "
            f"ORDER BY class_id LIMIT {page_size} OFFSET {offset}"
        )
        out = subprocess.check_output(
            [sys.executable, str(helper_path), str(page_size)],
            input=sql,
            text=True,
            timeout=90,
        )
        batch = json.loads(out)
        if not isinstance(batch, list) or not batch:
            break
        for item in batch:
            norm = _normalize_taxonomy_row(item)
            if norm:
                rows.append(norm)
        if len(batch) < page_size:
            break
        offset += page_size
    return rows


async def _fetch_taxonomy_via_catalog(base_url: str | None = None) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    offset = 0
    limit = 500
    async with CatalogClient(base_url=base_url, dry_run=False) as client:
        while True:
            resp = await client._request(
                "GET", "/example/taxonomy/classes", params={"limit": limit, "offset": offset}
            )
            batch = resp.get("classes") or []
            if not batch:
                break
            for item in batch:
                norm = _normalize_taxonomy_row(item)
                if norm:
                    rows.append(norm)
            if len(batch) < limit:
                break
            offset += limit
    return rows


async def load_or_sync_taxonomy(
    cache_path: Path | None = None,
    *,
    base_url: str | None = None,
    sql_helper: Path | None = None,
    force_refresh: bool = False,
) -> list[dict[str, Any]]:
    """Return cached official ETIM classes, syncing read-only once when absent."""
    target = (cache_path or default_taxonomy_cache()).resolve()
    if target.is_file() and not force_refresh:
        raw = json.loads(target.read_text(encoding="utf-8"))
        classes = raw.get("classes") if isinstance(raw, dict) else raw
        if isinstance(classes, list) and classes:
            return classes

    rows: list[dict[str, Any]] = []
    source = ""
    resolved_base = base_url or os.environ.get("CATALOG_BASE_URL")
    if resolved_base:
        rows = await _fetch_taxonomy_via_catalog(resolved_base)
        source = "catalog_api"

    if not rows:
        helper = (
            sql_helper
            or (Path(os.environ["ETIM_SQL_HELPER"]) if os.environ.get("ETIM_SQL_HELPER") else None)
        )
        if helper and helper.is_file():
            rows = _fetch_taxonomy_via_sql_helper(helper)
            source = f"sql_helper:{helper.name}"

    if not rows:
        raise RuntimeError(
            "No ETIM taxonomy source available. Set CATALOG_BASE_URL, "
            "ETIM_SQL_HELPER, or pass --taxonomy-file."
        )

    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".json.tmp")
    tmp.write_text(
        json.dumps({"source": source, "count": len(rows), "classes": rows}, ensure_ascii=False)
        + "\n",
        encoding="utf-8",
    )
    tmp.replace(target)
    return rows


class EtimTaxonomyIndex:
    """Catalog-aligned lexical ETIM index (head-noun boost, 37k synonyms, trade aliases)."""

    def __init__(self, classes: list[dict[str, Any]]) -> None:
        self.descriptions: dict[str, str] = {}
        self.groups: dict[str, str] = {}
        self.synonyms: dict[str, list[str]] = {}
        self.postings: dict[str, dict[str, float]] = defaultdict(dict)
        self.heads: dict[str, set[str]] = {}
        self.idf: dict[str, float] = {}
        self._by_desc_lower: dict[str, list[str]] = defaultdict(list)

        doc_freq: dict[str, int] = defaultdict(int)
        for raw in classes:
            norm = _normalize_taxonomy_row(raw)
            if not norm:
                continue
            cid = norm["class_id"]
            desc = norm["description"]
            syns = norm["synonyms"]
            self.descriptions[cid] = desc
            self.groups[cid] = norm["group"]
            self.synonyms[cid] = syns
            self._by_desc_lower[desc.casefold()].append(cid)

            heads = {head_noun(desc)}
            heads.update(head_noun(s) for s in syns)
            self.heads[cid] = {h for h in heads if h}

            # Mirror Catalog retrieval.py: description tokens = 1.0, synonym tokens = 0.6,
            # ETIM group deliberately excluded from postings to avoid dilution.
            weights: dict[str, float] = defaultdict(float)
            for tok in tokenize(desc):
                weights[tok] += 1.0
            for syn in syns:
                for tok in tokenize(syn):
                    weights[tok] += 0.6
            for tok, weight in weights.items():
                self.postings[tok][cid] = weight
                doc_freq[tok] += 1

        total = max(len(self.descriptions), 1)
        for tok, freq in doc_freq.items():
            self.idf[tok] = math.log(1 + total / (1 + freq))

    def search(
        self, query: str, *, limit: int = DEFAULT_CANDIDATE_LIMIT, industry: str | None = None
    ) -> list[tuple[str, float]]:
        q_tokens = _query_tokens(query)
        if not q_tokens:
            return []
        seen: dict[str, float] = {}
        for tok in q_tokens:
            seen.setdefault(tok, self.idf.get(tok, 0.0))
        total_idf = sum(seen.values()) or 1.0
        query_set = set(seen)

        scores: dict[str, float] = defaultdict(float)
        for tok, tok_idf in seen.items():
            if tok_idf <= 0:
                continue
            for cid, weight in self.postings.get(tok, {}).items():
                scores[cid] += tok_idf * min(weight, 1.0)

        for cid in list(scores):
            if self.heads.get(cid, set()) & query_set:
                scores[cid] *= _HEAD_NOUN_BOOST

        pool = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))[: limit * _POOL_MULTIPLIER]
        hints = INDUSTRY_GROUP_TOKENS.get((industry or "").lower())
        if hints:
            boosted: list[tuple[str, float]] = []
            for cid, sc in pool:
                if set(tokenize(self.groups.get(cid, ""))) & hints:
                    sc *= _INDUSTRY_BOOST
                boosted.append((cid, sc))
            pool = sorted(boosted, key=lambda kv: (-kv[1], kv[0]))

        return [(cid, sc / total_idf) for cid, sc in pool[:limit]]

    def format_candidate(self, cid: str) -> str:
        desc = self.descriptions.get(cid, "")
        grp = self.groups.get(cid, "")
        return f"{cid} {desc} [{grp}]" if grp else f"{cid} {desc}"

    def rank(
        self,
        product: dict[str, Any],
        *,
        limit: int = DEFAULT_CANDIDATE_LIMIT,
        industry: str | None = "electrical",
    ) -> list[str]:
        """Two-pass shortlist mirroring Catalog's `shortlist_catalog_evidence`."""
        name = str(product.get("product_name") or product.get("name") or product.get("h1") or "")
        cat = f"{product.get('category') or ''} {product.get('subcategory') or ''}"
        specs = product.get("specifications") or product.get("specs") or {}
        id_facts = " ".join(
            f"{k}: {v}" for k, v in specs.items() if str(k).casefold() in _IDENTITY_KEYS and v
        )
        context = " ".join(
            part
            for part in (
                str(product.get("description") or ""),
                id_facts,
                str(product.get("pdf_excerpt") or "")[:700],
            )
            if part
        )
        heading = f"{cat} {name}".strip()
        resolved_industry = _infer_industry(product, industry)

        # Pass 1: exact trade-term alias hits (highest priority, never crowds out base).
        exact_ids: list[str] = []
        combined = f"{heading} {context}"
        for pattern, term in _CATALOG_TERMS:
            if not re.search(pattern, combined, re.I):
                continue
            direct_hits = self._by_desc_lower.get(term.casefold()) or []
            if direct_hits:
                exact_ids.extend(direct_hits)
            else:
                for cid, _ in self.search(term, limit=5, industry=resolved_industry):
                    if self.descriptions.get(cid, "").casefold() == term.casefold():
                        exact_ids.append(cid)

        # Pass 2: focused heading + identity specs lexical query (handles bare model titles).
        focused_query = f"{heading} {id_facts}".strip()
        focused = [
            cid for cid, _ in self.search(focused_query, limit=limit, industry=resolved_industry)
        ]

        # Pass 3: full evidence query (heading + identity specs + description + PDF excerpt).
        base = [cid for cid, _ in self.search(combined, limit=limit, industry=resolved_industry)]

        # Pass 4: industry-neutral query so cross-trade items (tools/welding/fuses) stay visible.
        neutral = [cid for cid, _ in self.search(combined, limit=limit, industry=None)]

        # Merge using Catalog's `merge_hinted` reservation pattern.
        prioritized = [*exact_ids, *focused]
        ordered: list[str] = []
        seen: set[str] = set()
        for cid in [
            *prioritized[:_HINT_CANDIDATES],
            *base[:limit],
            *neutral[:10],
            *prioritized[_HINT_CANDIDATES:],
        ]:
            if cid in seen or cid not in self.descriptions:
                continue
            seen.add(cid)
            ordered.append(self.format_candidate(cid))
            if len(ordered) >= limit:
                break
        return ordered

    def rank_from_hint(
        self,
        hint: str,
        product: dict[str, Any] | None = None,
        *,
        existing_candidates: list[str] | None = None,
        limit: int = DEFAULT_CANDIDATE_LIMIT,
        industry: str | None = "electrical",
    ) -> list[str]:
        """Second-pass re-retrieval from an LLM `what_it_is` trade hint (mirrors `merge_hinted`)."""
        clean_hint = " ".join((hint or "").split()).strip()
        if not clean_hint:
            return list(existing_candidates or [])[:limit]
        resolved_industry = _infer_industry(product or {}, industry)

        hint_ids: list[str] = []
        for pattern, term in _CATALOG_TERMS:
            if not re.search(pattern, clean_hint, re.I):
                continue
            direct_hits = self._by_desc_lower.get(term.casefold()) or []
            if direct_hits:
                hint_ids.extend(direct_hits)
            else:
                for cid, _ in self.search(term, limit=5, industry=resolved_industry):
                    if self.descriptions.get(cid, "").casefold() == term.casefold():
                        hint_ids.append(cid)

        hint_ind = [
            cid for cid, _ in self.search(clean_hint, limit=limit, industry=resolved_industry)
        ]
        hint_any = [cid for cid, _ in self.search(clean_hint, limit=limit, industry=None)]

        existing_ids: list[str] = []
        for entry in existing_candidates or []:
            tok = str(entry).split()[0].upper() if str(entry).split() else ""
            if tok in self.descriptions:
                existing_ids.append(tok)

        ordered: list[str] = []
        seen: set[str] = set()
        for cid in [*hint_ids[:8], *hint_ind[:12], *hint_any[:8], *existing_ids]:
            if cid in seen or cid not in self.descriptions:
                continue
            seen.add(cid)
            ordered.append(self.format_candidate(cid))
            if len(ordered) >= limit:
                break
        return ordered
