from typing import Any
import os

class IntakeAgent:
    def run(self, report: dict[str, Any]) -> dict[str, Any]:
        text = " ".join(str(report.get(k, "")) for k in ("description", "location", "incident_type")).lower()
        signals = [s for s, ok in [("injury", any(x in text for x in ("injur", "bleeding", "unconscious"))), ("fire", "fire" in text), ("trapped people", any(x in text for x in ("trapped", "stuck", "under debris"))), ("flooding", any(x in text for x in ("flood", "water rising"))) ] if ok]
        return {"summary": str(report.get("description", "")).strip(), "location": str(report.get("location", "Unspecified")).strip(), "incident_type": str(report.get("incident_type", "Other")), "signals": signals}

class TriageAgent:
    def run(self, intake: dict[str, Any]) -> dict[str, Any]:
        text = (intake.get("summary", "") + " " + " ".join(intake.get("signals", []))).lower()
        if any(x in text for x in ("unconscious", "multiple injuries", "building collapse", "people trapped", "severe bleeding", "gas leak")): level, score = "critical", 95
        elif any(x in text for x in ("injury", "fire", "flood", "smoke", "bleeding", "trapped")): level, score = "high", 78
        elif any(x in text for x in ("power", "blocked road", "no water", "damage")): level, score = "moderate", 52
        else: level, score = "low", 25
        return {"severity": level, "priority_score": score, "reason": "Rule-based prototype assessment from reported hazards; a trained responder must verify."}

class ResourceAgent:
    def run(self, intake: dict[str, Any], triage: dict[str, Any]) -> list[dict[str, str]]:
        kind = intake.get("incident_type", "").lower(); signals = " ".join(intake.get("signals", [])).lower(); items=[]
        if "injury" in signals or triage["severity"] in ("critical", "high"): items.append({"resource":"Medical response team","reason":"Assess and provide first aid to potentially injured people","urgency":"Immediate"})
        if "fire" in signals or "fire" in kind: items.append({"resource":"Fire and rescue unit","reason":"Assess fire, smoke and safe evacuation needs","urgency":"Immediate"})
        if "flood" in signals or "flood" in kind: items.append({"resource":"Flood rescue / evacuation support","reason":"Check rising water and safe evacuation routes","urgency":"Immediate"})
        if "trapped people" in signals: items.append({"resource":"Specialist search and rescue","reason":"Locate and safely reach reported trapped people","urgency":"Immediate"})
        if not items: items.append({"resource":"Local response coordinator","reason":"Verify the report and determine appropriate assistance","urgency":"Review"})
        items.append({"resource":"Incident command / local authority","reason":"Validate information and coordinate official response","urgency":"As available"})
        return items

class CoordinationAgent:
    def run(self, intake: dict[str, Any], triage: dict[str, Any], resources: list[dict[str, str]]) -> list[str]:
        steps=["A human coordinator verifies the report, caller safety and exact location.","Contact the relevant local emergency authority through its official channel."]
        if triage["severity"] in ("critical","high"): steps.append("Escalate for urgent human review and dispatch decision.")
        steps.extend([f"Coordinate: {r['resource']} — {r['reason']}." for r in resources])
        steps.append("Record status updates and close the incident only after a responder confirms resolution.")
        return steps

async def gemini_enhance(result: dict[str, Any], report: dict[str, Any]) -> dict[str, Any]:
    key=os.getenv("GEMINI_API_KEY")
    if not key: return result
    try:
        from google import genai
        client=genai.Client(api_key=key)
        response=client.models.generate_content(model=os.getenv("GEMINI_MODEL","gemini-2.5-flash"),contents="Review this emergency coordination draft. Do not change severity or invent facts. Return concise plain-language responder notes and clearly mark uncertainty. REPORT: "+str(report)+" DRAFT: "+str(result))
        if response.text: result["ai_review_note"]=response.text.strip()
    except Exception:
        result["ai_review_note"]="Gemini enhancement unavailable; deterministic prototype assessment shown."
    return result
