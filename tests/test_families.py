from catalog_skills.families import (
    listed_codes,
    match_codes,
    ordering_grammar,
    parent_from_specs,
    suffix_options,
)

HAWKE = """501/453/UNIV
      ORDERING INFORMATION
      IF BRASS IS REQUIRED PLEASE OMIT MATERIAL SELECTION
         CABLE GLAND TYPE        SIZE        THREAD        MATERIAL        (OPTIONAL)
               453U               C           M32                            R
               453U               C           1.25          NP               R
      EXAMPLE CODE: 453UCM32R
"""


def test_configurable_family_gives_a_grammar_not_a_list() -> None:
    g = ordering_grammar([HAWKE], "https://x/sheet.pdf")
    assert g and g["kind"] == "configurable" and g["example"] == "453UCM32R"
    names = {s["name"]: s for s in g["segments"]}
    assert names["Thread"]["values"] == ["M32", "1.25"]
    assert names["Material"]["optional"] and names["(Optional)"]["optional"]
    assert g["source"] == "https://x/sheet.pdf#page=1"


def test_real_codes_fit_the_grammar_full_or_prefix() -> None:
    g = ordering_grammar([HAWKE])
    got = {m["code"]: m["match"] for m in match_codes(g, ["453UCM32R", "453UCM32",
                                                            "453UC1.25NPR", "453UDM40", "X1"])}
    assert got == {"453UCM32R": "full", "453UCM32": "full", "453UC1.25NPR": "full",
                   "453UDM40": "prefix"}


def test_pdf_listed_codes_and_parent_from_series_row() -> None:
    sheet = "HOW TO ORDER\nCAT NO    DESCRIPTION\nAB1204   4 in box\nAB1206   6 in box\n"
    assert listed_codes([sheet]) == ["AB1204", "AB1206"]
    assert parent_from_specs([["Color", "Gray"], ["Series", "Cable Glands Series"]]) == \
        "Cable Glands Series"


CHALMIT = """ORDER CODE
     STD. CAT NO.          LAMP        LAMP TYPE       LAMP HOLDER
     PRSE/218/BI               2X18W               G13          75
     PRSE/236/BI/EM            2X36W               G13          75
        /M25     M25 CABLE ENTRIES                   /LBE      LOOPING BOTH SIDES
        /3H              3 HOUR BATTERY DURATION
"""


def test_cat_no_column_and_suffix_options() -> None:
    assert listed_codes([CHALMIT]) == ["PRSE/218/BI", "PRSE/236/BI/EM"]
    opts = {o["suffix"]: o["meaning"] for o in suffix_options([CHALMIT])}
    assert opts == {"/M25": "M25 CABLE ENTRIES", "/LBE": "LOOPING BOTH SIDES",
                    "/3H": "3 HOUR BATTERY DURATION"}
