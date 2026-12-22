import asyncio

import pytest

from backend.app.agents import (
    CoordinationAgent,
    IntakeAgent,
    ResourceAgent,
    TriageAgent,
    gemini_enhance,
)


@pytest.mark.parametrize(
    ("description", "expected_signal"),
    [
        ("Two people are injured and one person is bleeding.", "injury"),
        ("A fire is spreading from a roadside shop.", "fire"),
        ("Two people are trapped under debris.", "trapped people"),
        ("Flooding is worsening and water is rising.", "flooding"),
    ],
)
def test_intake_extracts_expected_hazard_signals(description, expected_signal):
    intake = IntakeAgent().run(
        {
            "description": description,
            "location": "Synthetic test location",
            "incident_type": "Other",
        }
    )

    assert expected_signal in intake["signals"]
    assert intake["summary"] == description


@pytest.mark.parametrize(
    ("description", "expected_severity", "expected_score"),
    [
        ("A building collapse has left people trapped.", "critical", 95),
        ("A fire is producing heavy smoke.", "high", 78),
        ("A blocked road is causing local disruption.", "moderate", 52),
        ("A community event is proceeding normally.", "low", 25),
    ],
)
def test_triage_maps_synthetic_reports_to_expected_bands(
    description, expected_severity, expected_score
):
    intake = IntakeAgent().run(
        {
            "description": description,
            "location": "Synthetic test location",
            "incident_type": "Other",
        }
    )

    triage = TriageAgent().run(intake)

    assert triage["severity"] == expected_severity
    assert triage["priority_score"] == expected_score
    assert "must verify" in triage["reason"]


def test_resource_agent_suggests_fire_response_for_fire_report():
    intake = IntakeAgent().run(
        {
            "description": "A fire is spreading near nearby buildings.",
            "location": "Synthetic test location",
            "incident_type": "Fire",
        }
    )
    triage = TriageAgent().run(intake)

    resources = ResourceAgent().run(intake, triage)

    assert any(item["resource"] == "Fire and rescue unit" for item in resources)
    assert all({"resource", "reason", "urgency"} <= item.keys() for item in resources)


def test_resource_agent_uses_coordinator_fallback_when_no_hazard_is_detected():
    intake = IntakeAgent().run(
        {
            "description": "A routine report needs to be checked.",
            "location": "Synthetic test location",
            "incident_type": "Other",
        }
    )
    triage = TriageAgent().run(intake)

    resources = ResourceAgent().run(intake, triage)

    assert resources[0]["resource"] == "Local response coordinator"


def test_coordination_plan_keeps_human_authority_explicit():
    intake = IntakeAgent().run(
        {
            "description": "A building collapse has left people trapped.",
            "location": "Synthetic test location",
            "incident_type": "Building collapse",
        }
    )
    triage = TriageAgent().run(intake)
    resources = ResourceAgent().run(intake, triage)

    plan = CoordinationAgent().run(intake, triage, resources)

    assert any("human coordinator verifies" in step.lower() for step in plan)
    assert any("official channel" in step.lower() for step in plan)
    assert any("urgent human review" in step.lower() for step in plan)


def test_gemini_enhancement_is_optional_without_api_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    result = {
        "triage": {"severity": "high", "priority_score": 78},
        "human_review_required": True,
    }

    enhanced = asyncio.run(gemini_enhance(result, {"description": "Synthetic report"}))

    assert enhanced is result
    assert "ai_review_note" not in enhanced
