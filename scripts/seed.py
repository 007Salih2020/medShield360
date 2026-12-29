import json
from pathlib import Path
from app.config import Settings
from app.persistence.db import Store
from app.inventory.registry import register
from app.schemas import AssetInput
from scripts.setup import setup


def seed(store):
    for n in (1001, 1002):
        pid = f"PAT-{n}"
        resources = [
            {"resourceType": "Patient", "id": pid, "active": True,
             "name": [{"family": "Fictional", "given": [f"Demo{n}"]}],
             "meta": {"tag": [{"system": "urn:medshield", "code": "synthetic"}]}},
            {"resourceType": "Observation", "id": f"obs-{n}", "status": "final",
             "code": {"text": "Synthetic symptom"}, "subject": {"reference": f"Patient/{pid}"},
             "valueString": "mild cough"},
            {"resourceType": "AllergyIntolerance", "id": f"allergy-{n}",
             "clinicalStatus": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/allergyintolerance-clinical", "code": "active"}]},
             "code": {"text": "penicillin"}, "patient": {"reference": f"Patient/{pid}"}},
            {"resourceType": "MedicationStatement", "id": f"med-{n}", "status": "active",
             "medicationCodeableConcept": {"text": "DemoMed"}, "subject": {"reference": f"Patient/{pid}"},
             "dosage": [{"text": "5 mg"}]},
        ]
        bundle = {"resourceType": "Bundle", "type": "collection", "id": pid,
                  "entry": [{"fullUrl": f"https://synthetic.invalid/fhir/{r['resourceType']}/{r['id']}", "resource": r} for r in resources]}
        if not store.get("patient", pid):
            store.put("patient", bundle, pid)
    for asset_id, approved in [("scribe-demo", True), ("pending-demo", False)]:
        if not store.get("asset", asset_id):
            register(store, AssetInput(asset_id=asset_id, owner="Northstar Clinical Engineering", approved=approved).model_dump())


if __name__ == "__main__":
    settings = Settings()
    setup(settings.data_dir)
    store = Store(settings)
    seed(store)
    for item in store.all("patient"):
        Path(f"fixtures/synthetic_fhir/{item['id']}.json").write_text(json.dumps(item, indent=2))
    print("Seeded two fictional FHIR bundles and two AI assets.")
