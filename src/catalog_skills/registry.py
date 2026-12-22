"""Progressive discovery for `.agents/skills/*/SKILL.md` folders."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SkillMeta:
    name: str
    description: str
    skill_dir: Path

    @property
    def skill_file(self) -> Path:
        return self.skill_dir / "SKILL.md"


def default_skills_dir(start: Path | None = None) -> Path:
    """Locate `.agents/skills` (repo checkout), cwd, or wheel-bundled skills."""
    origin = (start or Path(__file__)).resolve()
    for parent in (origin, *origin.parents):
        candidate = parent / ".agents" / "skills"
        if candidate.is_dir():
            return candidate
    cwd_candidate = Path.cwd() / ".agents" / "skills"
    if cwd_candidate.is_dir():
        return cwd_candidate
    bundled = Path(__file__).resolve().parent / "_bundled_skills"
    if bundled.is_dir():
        return bundled
    return cwd_candidate


def _read_frontmatter(path: Path) -> dict[str, str]:
    """Read only the leading YAML frontmatter block without loading the full body."""
    meta: dict[str, str] = {}
    with path.open("r", encoding="utf-8") as handle:
        first = handle.readline()
        if first.strip() != "---":
            return meta
        current_key: str | None = None
        folded_lines: list[str] = []
        for raw_line in handle:
            stripped = raw_line.strip()
            if stripped == "---":
                break
            if current_key and (raw_line.startswith(" ") or raw_line.startswith("\t")):
                folded_lines.append(stripped)
                continue
            if current_key and folded_lines:
                meta[current_key] = " ".join(folded_lines).strip()
                current_key = None
                folded_lines = []
            if ":" not in raw_line:
                continue
            key, _, val = raw_line.partition(":")
            key = key.strip()
            val = val.strip()
            if val in {">", ">-", "|", "|-"}:
                current_key = key
                folded_lines = []
            else:
                meta[key] = val.strip("\"'")
        if current_key and folded_lines:
            meta[current_key] = " ".join(folded_lines).strip()
    return meta


def discover_skills(skills_dir: Path | None = None) -> dict[str, SkillMeta]:
    """Load only YAML frontmatter (`name`, `description`) from each skill folder."""
    root = (skills_dir or default_skills_dir()).resolve()
    if not root.is_dir():
        return {}
    found: dict[str, SkillMeta] = {}
    for skill_md in sorted(root.glob("*/SKILL.md")):
        fm = _read_frontmatter(skill_md)
        name = fm.get("name") or skill_md.parent.name
        description = fm.get("description") or ""
        found[name] = SkillMeta(name=name, description=description, skill_dir=skill_md.parent)
    return found


def load_skill_body(name: str, skills_dir: Path | None = None) -> str:
    """Load a skill's Markdown body on demand after frontmatter discovery."""
    skills = discover_skills(skills_dir)
    if name not in skills:
        raise KeyError(f"Unknown skill: {name!r}")
    raw = skills[name].skill_file.read_text(encoding="utf-8")
    if not raw.startswith("---"):
        return raw.strip()
    parts = raw.split("---", 2)
    return parts[2].strip() if len(parts) == 3 else raw.strip()
