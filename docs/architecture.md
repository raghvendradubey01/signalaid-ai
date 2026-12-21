# SignalAid AI — Architecture Notes

## Objective
Convert an unstructured incident report into an explainable, human-reviewable response brief.

## Agent responsibilities
1. Intake: preserve the submitted description, normalise incident fields and extract simple hazard signals.
2. Triage: apply transparent prototype heuristics to estimate severity and priority. This is not a validated emergency triage protocol.
3. Resource: map detected hazards to candidate response capabilities. It does not dispatch or check availability.
4. Coordination: produce a checklist for a human coordinator to verify and execute through official channels.
5. Optional Gemini enhancement: add a plain-language review note. It must not override deterministic severity or invent facts.

## API
- GET /api/health — service health.
- POST /api/analyze — accepts description, location and incident_type; returns incident signals, severity, score, recommended resources, coordination plan and human_review_required.

## Next research and validation
- Establish an evidence-based taxonomy with emergency-management subject-matter experts.
- Validate severity mapping against approved local protocols before real-world use.
- Test false-positive and false-negative rates using reviewed synthetic scenarios.
- Define data retention, consent, security, audit logging and access-control policies before collecting real reports.
- Evaluate accessibility, low-bandwidth behaviour and multilingual intake with representative users.
