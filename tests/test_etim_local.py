import json

from catalog_skills.etim_local import RULES_DIR, classify, load_rules
from catalog_skills.etim_taxonomy import EtimTaxonomyIndex, default_taxonomy_cache


def test_rule_then_group_then_model_queue() -> None:
    taxonomy = EtimTaxonomyIndex(json.loads(default_taxonomy_cache().read_text())["classes"])
    products = [
        {"url": "a", "name": "HC6 LED 6in Downlight", "description": "", "family": "HC6"},
        {"url": "b", "name": "HC6 LED 6in Downlight trim", "description": "", "family": "HC6"},
        {"url": "c", "name": "61RWWW", "description": "", "family": "HC6"},
        {"url": "d", "name": "XQ-17 bracket", "description": "", "family": ""},
    ]
    rows = {r["url"]: r for r in classify(products, load_rules(RULES_DIR), taxonomy)}
    assert rows["a"]["tier"] == "rule" and rows["a"]["class_id"] == "EC001744"
    assert rows["c"]["tier"] == "group" and rows["c"]["class_id"] == rows["a"]["class_id"]
    assert rows["d"]["tier"] == "model" and len(rows["d"]["candidates"]) >= 10
