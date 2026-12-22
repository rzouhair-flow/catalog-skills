import csv
import json

from catalog_skills.etim_consensus import ballot, tally


def _votes(path, rows):
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["key", "class_id", "confidence", "rationale"])
        w.writerows(rows)


def _read(path):
    with open(path, newline="") as fh:
        return {r["key"]: r for r in csv.DictReader(fh)}


def test_two_voters_then_tiebreak(tmp_path) -> None:
    cands = ["EC001744 Downlight/spot/floodlight [Luminaires]",
             "EC002892 Ceiling-/wall luminaire [Luminaires]"]
    with open(tmp_path / "needs-model.jsonl", "w") as fh:
        for k in ("agree", "split", "outside", "done"):
            fh.write(json.dumps({"key": k, "members": 1, "names": [k], "candidates": cands}) + "\n")
    _votes(tmp_path / "model-decisions.csv",
           [["done", "EC002892", 0.8, "kept"], ["split", "", 0, "none"]])
    assert ballot(tmp_path, redo_none=True) == {"keys": 4, "ballot": 3, "carried": 1}
    c = tmp_path / "consensus"
    _votes(c / "votes-gemini.csv",
           [["agree", "EC001744", 0.8, "a"], ["split", "EC001744", 0.7, "b"],
                                    ["outside", "EC999999", 0.9, "c"]])
    _votes(c / "votes-claude.csv",
           [["agree", "EC001744", 0.9, "a"], ["split", "EC002892", 0.7, "b"],
                                    ["outside", "", 0, "c"]])
    s = tally(tmp_path, ["gemini", "claude"])
    assert s["agreed_class"] == 1 and s["agreed_none"] == 1 and s["disputed"] == 1
    d = _read(tmp_path / "model-decisions.csv")
    assert d["agree"]["class_id"] == "EC001744" and d["agree"]["confidence"] == "0.9"
    assert d["done"]["class_id"] == "EC002892" and d["split"]["class_id"] == ""
    with open(c / "disputes.jsonl") as fh:
        assert [json.loads(x)["key"] for x in fh] == ["split"]
    _votes(c / "votes-codex.csv", [["split", "EC002892", 0.8, "tie"]])
    s = tally(tmp_path, ["gemini", "claude", "codex"])
    d = _read(tmp_path / "model-decisions.csv")
    assert d["split"]["class_id"] == "EC002892" and s["disputed"] == 0
