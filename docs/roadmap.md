# Three-year capability roadmap — planned, not implemented

| Horizon | Capability | Dependency / decision gate |
|---|---|---|
| Year 1 | Standardized ownership inventory, approved gateway, adversarial baselines | Named sponsors, enterprise IAM, private pilot, clinical/privacy review |
| Year 2 | Scale SOC delivery, model release governance and jurisdiction/segment overlays | Production telemetry, approved connectors, validated evaluations and support ownership |
| Year 3 | Enterprise agent assurance and privacy-preserving interoperability | Approved EHR interfaces, mature access governance, independent safety/security assurance |

## Investment-case template (hypothetical inputs)

Start with a bounded 3-month pilot. Illustrative staffing assumptions: 1 security lead, 1 platform
engineer, 0.5 application engineer, 0.2 privacy/legal specialist and 0.2 clinical reviewer. These
are planning inputs, not Fresenius staffing facts or approved budgets. Replace every input with
local estimates and existing-team allocations.

Annual labor cost = allocated FTE × fully loaded annual cost. Technology cost = gateway/AI-SPM/
DLP/SOC licenses + cloud compute/storage/network + model usage + support. Add validation,
training, incident exercises, audit review and migration costs. Avoid double-counting existing
enterprise tooling. Savings hypothesis = affected workflow volume × verified time reduction ×
loaded cost, minus correction/false-positive effort. Do not assume a time reduction before a pilot.
Use low/base/high adoption and usage scenarios; report both costs and uncertainty, not invented ROI.

## KPIs and risk register

| KPI | Formula / evidence |
|---|---|
| Ownership completeness | Assets with accepted accountable owner / discovered in-scope assets |
| Unauthorized reads | Number of forbidden patient reads observed in instrumented tests |
| Fixture prevention rate | Correctly blocked adversarial cases / executed adversarial cases |
| Benign false positives | Benign cases incorrectly denied / executed benign cases |
| Triage latency | Incident acknowledged time minus observed time; not yet implemented |
| Review workload | Corrected drafts / reviewed drafts; clinical validation still needed |
| Evidence coverage | Controls with linked artifacts / catalog controls; not compliance percentage |

Key risks: scope creep into diagnosis, false assurance from tiny corpora, identity/key compromise,
cloud/tenant misconfiguration, insufficient local-language privacy detection, operational ownership
gaps and unsupported legal conclusions. Owners: clinical safety, AI security, IAM/platform,
cloud security, privacy/DPO, SOC management and legal respectively. Production release requires
risk acceptance and tested mitigations, not a successful portfolio demo.
