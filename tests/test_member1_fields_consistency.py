from member1.consistency import analyze_consistency
from member1.fields import extract_fields, get_primary_fields


def test_extracts_candidate_document_fields():
    text = "\n".join(
        [
            "Name: Harish Reddy",
            "Certificate ID: CERT-101",
            "Issuer: Example University",
            "Course: BTech CSE",
            "Date: 2026-08-25",
        ]
    )

    fields = extract_fields(text)

    assert fields["name"] == ["Harish Reddy"]
    assert fields["certificate_id"] == ["CERT-101"]
    assert fields["issuer"] == ["Example University"]
    assert fields["course"] == ["BTech CSE"]
    assert fields["date"] == ["2026-08-25"]


def test_primary_fields_returns_first_value_and_none_for_missing():
    fields = {"name": ["Harish Reddy", "H. Reddy"], "issuer": []}

    assert get_primary_fields(fields) == {
        "name": "Harish Reddy",
        "issuer": None,
    }


def test_consistency_flags_conflicting_values_but_ignores_duplicates():
    fields = {
        "name": ["Harish Reddy", "Harish Reddy"],
        "certificate_id": ["CERT-101", "CERT-102"],
        "issuer": ["Example University"],
        "date": ["2026-08-25"],
    }

    result = analyze_consistency(fields)

    assert result["consistent"] is False
    assert result["summary"]["high"] == 1
    assert result["findings"][0]["type"] == "certificate_id_inconsistency"


def test_missing_required_fields_are_reported_as_medium_findings():
    result = analyze_consistency({"name": ["Harish Reddy"]})

    missing = [item for item in result["findings"] if item["type"] == "missing_field"]
    assert len(missing) == 3
    assert all(item["severity"] == "medium" for item in missing)
