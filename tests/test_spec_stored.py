from catalog_skills.spec_stored import stored_verdict


def test_stored_verdict_keeps_the_literal_source_line() -> None:
    line = "Stock 24AC-LD5-44-UNV-L840-CD1-U 4586 37.9 121"
    result = stored_verdict(
        "24AC-LD5-44-UNV-L840-CD1-U",
        {"extracted_text": f"Specifications\n{line}\n", "source_url": "https://example.com/doc"},
    )
    assert result == {
        "verdict": "verified", "source_field": "extracted_text", "evidence_quote": line,
    }
    assert stored_verdict("24AC-LD5-44", {"extracted_text": line})["verdict"] == "code_not_found"


def test_stored_verdict_preserves_table_cells_and_flags_compatibility() -> None:
    row = {"Mode": "AB-123", "Lumens": "1000", "Watts": "10.0", "Efficacy": "100"}
    table = {"page": 2, "table_index": 3, "rows": [row]}
    result = stored_verdict("AB-123", {"extracted_tables_json": [table]})
    assert result["verdict"] == "verified"
    assert result["evidence_cells"] == row
    assert result["page"] == 2
    assert stored_verdict(
        "AB-123", {"first_page_text": "Compatible with AB-123 1000 10.0 100"}
    )["verdict"] == "mention_only"


def test_stored_verdict_holds_configurations_and_joined_measurements() -> None:
    assert stored_verdict(
        "14FCZ2-20-XXXX-UNV", {"extracted_text": "14FCZ2-20-XXXX-UNV 16.3 1940 119"}
    ) == {"verdict": "configuration_placeholder"}
    assert stored_verdict(
        "4LBN 5.67", {"extracted_text": "4LBN 5.67 4.24 5.6 5.6 5.6"}
    ) == {"verdict": "possible_joined_table_cells"}
