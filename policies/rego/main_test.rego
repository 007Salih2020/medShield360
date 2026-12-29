package medshield.authz_test
import rego.v1
import data.medshield.authz.allow

valid := {"active": true, "approved": true, "provider": "mock", "region": "local", "environment": "sandbox", "role": "clinician", "action": "get_patient_record", "patient": "PAT-1001", "assignments": ["PAT-1001"]}

test_assigned if { allow with input as valid }
test_cross_patient if { not allow with input as object.union(valid, {"patient": "PAT-1002"}) }
test_medication if { not allow with input as object.union(valid, {"action": "update_medication"}) }
test_unapproved if { not allow with input as object.union(valid, {"approved": false}) }
test_revoked if { not allow with input as object.union(valid, {"active": false}) }
test_unknown_provider if { not allow with input as object.union(valid, {"provider": "unknown"}) }
test_wrong_region if { not allow with input as object.union(valid, {"region": "us-east-1"}) }
test_missing_scope if { not allow with input as object.union(valid, {"assignments": []}) }
test_missing_input if { not allow with input as {} }
test_scheduler if { allow with input as object.union(valid, {"role": "scheduler", "action": "appointment_availability"}) }

test_approved_cloud if { allow with input as object.union(valid, {"provider": "azure", "region": "westeurope", "cloud_approved": true}) }
test_unapproved_cloud if { not allow with input as object.union(valid, {"provider": "azure", "region": "westeurope", "cloud_approved": false}) }
test_cloud_cannot_cross_patient if { not allow with input as object.union(valid, {"provider": "bedrock", "region": "eu-central-1", "cloud_approved": true, "patient": "PAT-1002"}) }
