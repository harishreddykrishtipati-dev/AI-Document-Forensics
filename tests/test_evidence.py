from veridoc.analysis.evidence import aggregate_evidence


def test_aggregate_evidence_combines_consistency_and_formatting_findings():
    forensics = {
        "fingerprint": {"status": "complete", "value": "abc123"},
        "metadata": {"status": "complete", "has_metadata": False, "metadata": {}},
        "formatting": {
            "status": "complete",
            "anomalies": [{
                "page": 2,
                "text_excerpt": "Changed name",
                "font": "Courier",
                "size": 14,
                "reason": "This text style occurs infrequently.",
                "severity": "review",
            }],
        },
        "visual": {"status": "complete", "image_count": 0, "images": []},
        "ela": {"status": "complete", "image_count": 0, "images": []},
    }
    consistency = {
        "findings": [{
            "type": "name_inconsistency",
            "severity": "high",
            "field": "name",
            "values": ["A Person", "B Person"],
            "evidence": "Multiple different name values were detected.",
        }]
    }

    result = aggregate_evidence(forensics, consistency)

    assert result["status"] == "complete"
    assert result["summary"]["total_findings"] == 2
    assert result["summary"]["by_severity"]["high"] == 1
    assert result["summary"]["by_severity"]["low"] == 1
    assert [item["source"] for item in result["findings"]] == ["consistency", "formatting"]
    assert result["findings"][0]["details"]["values"] == ["A Person", "B Person"]
    assert result["findings"][1]["details"]["page"] == 2
    assert "No single observation proves tampering" in result["review_note"]


def test_missing_metadata_and_visuals_are_not_promoted_to_findings():
    forensics = {
        "fingerprint": {"status": "complete"},
        "metadata": {"status": "complete", "has_metadata": False, "metadata": {}},
        "formatting": {"status": "not_applicable", "anomalies": []},
        "visual": {"status": "complete", "image_count": 0, "images": []},
        "ela": {"status": "complete", "image_count": 0, "images": []},
    }

    result = aggregate_evidence(forensics)

    assert result["findings"] == []
    assert result["summary"]["total_findings"] == 0
    assert result["status"] == "complete"


def test_failed_analyzer_is_reported_as_unavailable_not_as_a_finding():
    forensics = {
        "fingerprint": {"status": "complete"},
        "metadata": {"status": "error", "error": "Malformed metadata"},
        "formatting": {"status": "complete", "anomalies": []},
        "visual": {"status": "complete", "images": []},
        "ela": {"status": "complete", "images": []},
    }

    result = aggregate_evidence(forensics)

    assert result["status"] == "partial"
    assert result["findings"] == []
    assert result["summary"]["unavailable_sources"] == 1
    assert result["unavailable_sources"][0]["source"] == "metadata"


def test_aggregate_evidence_rejects_invalid_inputs():
    try:
        aggregate_evidence([])
    except TypeError as error:
        assert "forensics must be a dictionary" in str(error)
    else:
        raise AssertionError("Expected invalid forensics input to be rejected")
