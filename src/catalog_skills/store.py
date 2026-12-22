"""Filesystem workspace, `lean_view` cache hydrator, and cost/token metrics ledger."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

_SAME_AS_RE = re.compile(r"^Same as (?:the )?(?:first|earlier)\b", re.IGNORECASE)
_SAFE_NAME_RE = re.compile(r"[^A-Za-z0-9._-]+")


def _safe_slug(value: str) -> str:
    return _SAFE_NAME_RE.sub("_", value.strip()) or "item"


def _atomic_write_json(path: Path, data: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)
    return path


@dataclass
class MetricsLedger:
    path: Path
    entries: list[dict[str, Any]] = field(default_factory=list)

    @classmethod
    def load(cls, path: Path) -> MetricsLedger:
        if path.is_file():
            raw = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(raw, dict) and isinstance(raw.get("units"), list):
                return cls(path=path, entries=list(raw["units"]))
        return cls(path=path)

    def record(
        self,
        *,
        skill: str,
        item_id: int | str,
        model: str | None,
        input_tokens: int = 0,
        cached_tokens: int = 0,
        output_tokens: int = 0,
        cost_usd: float | None = None,
        retries: int = 0,
        accepted: int = 0,
        dropped: int = 0,
        validation_errors: int = 0,
        status: str = "ok",
    ) -> dict[str, Any]:
        entry = {
            "timestamp": datetime.now(UTC).isoformat(),
            "skill": skill,
            "item_id": item_id,
            "model": model or "deterministic",
            "input_tokens": input_tokens,
            "cached_tokens": cached_tokens,
            "output_tokens": output_tokens,
            "cost_usd": round(cost_usd, 6) if isinstance(cost_usd, (int, float)) else None,
            "retries": retries,
            "accepted": accepted,
            "dropped": dropped,
            "validation_errors": validation_errors,
            "status": status,
        }
        self.entries.append(entry)
        self.save()
        return entry

    def summary(self) -> dict[str, Any]:
        priced = [
            e["cost_usd"]
            for e in self.entries
            if isinstance(e.get("cost_usd"), (int, float))
        ]
        return {
            "unit_count": len(self.entries),
            "input_tokens": sum(int(e.get("input_tokens") or 0) for e in self.entries),
            "cached_tokens": sum(int(e.get("cached_tokens") or 0) for e in self.entries),
            "output_tokens": sum(int(e.get("output_tokens") or 0) for e in self.entries),
            "cost_usd": round(sum(priced), 6) if priced else 0.0,
            "retries": sum(int(e.get("retries") or 0) for e in self.entries),
            "accepted": sum(int(e.get("accepted") or 0) for e in self.entries),
            "dropped": sum(int(e.get("dropped") or 0) for e in self.entries),
            "validation_errors": sum(int(e.get("validation_errors") or 0) for e in self.entries),
        }

    def save(self) -> Path:
        return _atomic_write_json(
            self.path,
            {"summary": self.summary(), "units": self.entries},
        )


class RunStore:
    """Disk-backed run state under `runs/<run_id>/`."""

    def __init__(self, run_dir: Path) -> None:
        self.run_dir = run_dir.resolve()
        self.cache_dir = self.run_dir / "cache"
        self.units_dir = self.run_dir / "units"
        self.pages_dir = self.run_dir / "pages"
        self.metrics = MetricsLedger.load(self.run_dir / "metrics.json")

    def save_json(self, rel_path: str, data: Any) -> Path:
        return _atomic_write_json(self.run_dir / rel_path, data)

    def load_json(self, rel_path: str) -> Any:
        return json.loads((self.run_dir / rel_path).read_text(encoding="utf-8"))

    def append_progress(self, line: str) -> Path:
        path = self.run_dir / "progress.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        with path.open("a", encoding="utf-8") as handle:
            handle.write(f"- [{stamp}] {line.strip()}\n")
        return path

    def hydrate_etim_unit(self, raw: dict[str, Any]) -> dict[str, Any]:
        """Cache unit 1 instructions/schema/features and resolve `lean_view` pointers.

        Catalog's `work.lean_view` replaces repeated `instructions`,
        `response_schema`, and `features` on unit 2+ with `"Same as ..."` text.
        Hydrating from disk lets every agent call stay single-turn and stateless.
        """
        unit = raw.get("unit")
        if not isinstance(unit, dict):
            return dict(raw)
        kind = str(unit.get("kind") or "unknown")
        out = dict(raw)
        kind_cache_path = self.cache_dir / "kinds" / f"{_safe_slug(kind)}.json"
        cached_kind: dict[str, Any] = (
            json.loads(kind_cache_path.read_text(encoding="utf-8"))
            if kind_cache_path.is_file()
            else {}
        )
        dirty_kind = False
        for key in ("instructions", "response_schema"):
            value = out.get(key)
            if isinstance(value, str) and _SAME_AS_RE.match(value):
                if key not in cached_kind:
                    raise ValueError(
                        f"Lean unit referenced cached {key!r} for kind {kind!r}, "
                        f"but cache file {kind_cache_path} has no prior entry"
                    )
                out[key] = cached_kind[key]
            elif value is not None:
                cached_kind[key] = value
                dirty_kind = True
        if dirty_kind:
            _atomic_write_json(kind_cache_path, cached_kind)

        etim_class = out.get("etim_class")
        class_id = etim_class.get("id") if isinstance(etim_class, dict) else None
        if class_id and "features" in out:
            feat_path = (
                self.cache_dir / "features" / f"{_safe_slug(kind)}-{_safe_slug(str(class_id))}.json"
            )
            features = out.get("features")
            if isinstance(features, str) and _SAME_AS_RE.match(features):
                if not feat_path.is_file():
                    raise ValueError(
                        f"Lean unit referenced cached features for ({kind!r}, {class_id!r}), "
                        f"but {feat_path} does not exist"
                    )
                out["features"] = json.loads(feat_path.read_text(encoding="utf-8"))["features"]
            elif features is not None:
                _atomic_write_json(feat_path, {"class_id": class_id, "features": features})
        return out
