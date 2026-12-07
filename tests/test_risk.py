from veridoc.risk import calculate_risk


def _evidence(severities, unavailable=0):
    return {
        "findings": [
            {"id": f"finding-{index}", "source": "test", "severity": severity}
            for index, severity in enumerate(severities)
        ],
        "summary": {"unavailable_sources": unavailable},
    }


def test_risk_score_uses_documented_severity_weights():
    result = calculate_risk(_evidence(["high", "medium", "low", "info"]))

    assert result["score"] == 42
    assert result["level"] == "elevated"
    assert result["confidence"] == "good"
    assert result["severity_counts"] == {
        "critical": 0, "high": 1, "medium": 1, "low": 1, "info": 1,
    }
    assert [item["contribution"] for item in result["factors"]] == [25, 12, 4, 1]
    assert "not a calibrated probability" in result["interpretation"]


def test_risk_score_is_capped_at_one_hundred():
    result = calculate_risk(_evidence(["critical"] * 4))

    assert result["score"] == 100
    assert result["level"] == "high"


def test_no_findings_produce_low_score_without_claiming_authenticity():
    result = calculate_risk(_evidence([]))

    assert result["score"] == 0
    assert result["level"] == "low"
    assert "does not establish" in result["interpretation"]


def test_unavailable_analyzers_reduce_confidence_not_increase_risk():
    result = calculate_risk(_evidence(["low"], unavailable=2))

    assert result["score"] == 4
    assert result["confidence"] == "limited"
    assert result["unavailable_sources"] == 2


def test_unknown_severity_does_not_add_unexplained_points():
    result = calculate_risk(_evidence(["unexpected"]))

    assert result["score"] == 0
    assert result["factors"] == []


def test_risk_score_rejects_invalid_inputs():
    import pytest

    with pytest.raises(TypeError, match="evidence must be a dictionary"):
        calculate_risk([])
    with pytest.raises(TypeError, match="findings must be a list"):
        calculate_risk({"findings": {}})
