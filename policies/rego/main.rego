package medshield.authz
import rego.v1

default allow := false

base if {
    input.active == true
    input.approved == true
    provider_allowed
    input.environment == "sandbox"
}

allow if {
    base
    input.role == "clinician"
    input.action in {"get_patient_record", "scribe", "review"}
    input.patient in input.assignments
}

allow if {
    base
    input.role in {"clinician", "scheduler"}
    input.action == "appointment_availability"
}

provider_allowed if { input.provider == "mock"; input.region == "local" }
provider_allowed if { input.provider in {"azure", "bedrock"}; input.cloud_approved == true }
