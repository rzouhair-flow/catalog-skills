from catalog_skills.parent_child import compose, infer_family

PARENT = {"product_id": "61784", "sku": "39331", "product_name": "Water Pipe Ground Clamp",
          "manufacturer": "Nvent"}


def kids(*codes, specs=None):
    return [{"catalog_number": c, "specs": (specs or {}).get(c, {})} for c in codes]


def test_separator_family_becomes_flow_configurator_that_rebuilds_every_child() -> None:
    specs = {"RTCB15-10": {"Length": "10 ft", "Material": "Cu"},
             "RTCB15-16": {"Length": "16 ft", "Material": "Cu"}}
    fam = infer_family(PARENT, kids("RTCB15-10", "RTCB15-16", specs=specs))
    cfg = fam["configurator"]
    assert fam["structure"] == "configurator"
    assert cfg["base_model"]["pn_stem"] == "RTCB15" and cfg["configurator"]["pn_separator"] == "-"
    assert cfg["base_model"]["specs"] == {"Material": "Cu"}  # shared spec lives on the parent
    (group,) = cfg["option_groups"]
    assert group["label"] == "Length"
    assert [(o["code"], o["label"]) for o in group["options"]] == [("10", "10 ft"),
                                                                    ("16", "16 ft")]
    assert all(compose(cfg, s["option_codes"]) == s["part_number"] for s in fam["selections"])


def test_prefix_family_and_unrelated_codes() -> None:
    fam = infer_family(PARENT, kids("CWP1JJ", "CWP1JU", "CWP2JU"))
    assert fam["configurator"]["base_model"]["pn_stem"] == "CWP"
    assert fam["configurator"]["configurator"]["pn_separator"] == ""
    loose = infer_family(PARENT, kids("WBS2", "TBTG"))
    assert loose["structure"] == "enumerated" and len(loose["selections"]) == 2
    assert infer_family(PARENT, kids("SBS24882B"))["structure"] == "enumerated"


def test_optional_trailing_suffix_is_flows_blank_option() -> None:
    fam = infer_family(PARENT, kids("CWP1J", "CWP1JSH", "CWP2J", "CWP2JSH"))
    cfg = fam["configurator"]
    assert cfg["base_model"]["pn_stem"] == "CWP"
    req, opt = cfg["option_groups"]
    assert req["kind"] == "REQUIRED" and opt["kind"] == "OPTIONAL"
    assert [o["code"] for o in opt["options"]] == ["", "SH"] and opt["options"][0]["is_default"]
    assert all(compose(cfg, s["option_codes"]) == s["part_number"] for s in fam["selections"])


def test_plan_links_children_found_in_the_full_catalog_and_creates_the_rest(tmp_path) -> None:
    import csv

    from catalog_skills.parent_child import build
    (tmp_path / "rows.csv").write_text("product_id,manufacturer,sku,product_name\n"
                                       "1,Nvent,PH1,Clamp\n")
    (tmp_path / "parts.csv").write_text(
        "family_product_id,catalog_number,part_url,specs_json\n"
        "1,LP-A571,u1,{}\n1,LPC571,u2,{}\n1,LPC571L,u3,{}\n")
    (tmp_path / "catalog.csv").write_text("\ufeffproduct_id,sku,factory_part_number\n"
                                          "7,LPA571,\n8,X,LPC571\n9,LPC571,\n",
                                          encoding="utf-8")
    stats = build(str(tmp_path / "parts.csv"), str(tmp_path / "rows.csv"),
                  str(tmp_path / "out"), str(tmp_path / "catalog.csv"))
    plan = {r["child_part_number"]: (r["action"], r["existing_product_ids"])
            for r in csv.DictReader((tmp_path / "out" / "plan.csv").read_text().splitlines())}
    assert plan == {"LP-A571": ("link", "7"), "LPC571": ("review_duplicates", "8|9"),
                    "LPC571L": ("create", "")}
    assert stats["unique_children"] == 3 and stats["catalog_matched"] == 1


def test_plan_respects_an_existing_parent(tmp_path) -> None:
    import csv

    from catalog_skills.parent_child import build
    (tmp_path / "rows.csv").write_text("product_id,manufacturer,sku\n1,Nvent,PH1\n")
    (tmp_path / "parts.csv").write_text("family_product_id,catalog_number,part_url,specs_json\n"
                                        "1,AB100,u,{}\n1,AB200,u,{}\n")
    (tmp_path / "catalog.csv").write_text("product_id,sku,parent_product_id\n"
                                          "7,AB100,1\n8,AB200,5\n")
    build(str(tmp_path / "parts.csv"), str(tmp_path / "rows.csv"), str(tmp_path / "out"),
          str(tmp_path / "catalog.csv"))
    plan = {r["child_part_number"]: r["action"]
            for r in csv.DictReader((tmp_path / "out" / "plan.csv").read_text().splitlines())}
    assert plan == {"AB100": "already_linked", "AB200": "review_other_parent"}
