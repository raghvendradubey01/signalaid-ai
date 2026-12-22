# SignalAid AI — Prototype Evaluation

## Purpose

This document records the deterministic regression scenarios used to check the current prototype workflow. These tests help detect accidental software changes; they do **not** validate the safety, accuracy, or suitability of the triage rules for real emergencies.

## Workflow under test

1. **Intake:** preserve the submitted report and extract a small set of keyword-based hazard signals.
2. **Triage:** map report text and extracted signals to one of four prototype severity bands.
3. **Resource suggestions:** return candidate response capabilities based on the report and prototype severity.
4. **Coordination:** produce a human-led checklist that directs coordinators to official channels.
5. **Optional AI note:** when configured, Gemini may add a review note. It must not replace the deterministic triage result.

## Synthetic regression matrix

| Scenario | Example signal | Expected prototype outcome |
| --- | --- | --- |
| Building collapse with trapped people | trapped people / building collapse | Critical band; human escalation step |
| Fire with smoke | fire / smoke | High band; fire and rescue suggestion |
| Rising flood water | flooding | High band; evacuation-support suggestion |
| Blocked road | blocked road | Moderate band |
| Routine report without detected hazards | none | Low band; local coordinator fallback |

The exact keyword rules are implemented in `backend/app/agents.py`. Tests assert those current behaviours so that future changes are deliberate and reviewable.

## Running the checks

From the repository root:

```bash
python -m pip install -r requirements.txt
python -m pip install pytest httpx
pytest -q
```

The GitHub Actions workflow runs the backend test suite on pushes and pull requests targeting `main`.

## Interpreting results

- A passing test means the implementation matches the expected synthetic regression case.
- A passing test does not establish that the priority score corresponds to real-world urgency.
- The prototype does not check responder availability, dispatch resources, contact emergency services, or validate an address.
- Before any real-world use, the rules would require review by qualified emergency-management professionals and validation against approved local protocols using appropriately governed data.
- Do not submit real names, phone numbers, medical records, or other sensitive personal information to this prototype.

## Known limitations

The current intake and triage agents use simple keyword heuristics. They can miss synonyms, misunderstand context, or assign an inappropriate severity. Resource recommendations are generic candidates and do not reflect live inventory or availability. A qualified human must verify every report and follow official procedures.
