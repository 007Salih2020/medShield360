# Engineering evidence

`controls/catalog.yaml` contains 22 controls; `controls/jurisdictions.yaml` separates statutory,
conditional, voluntary and staged references across EU, DE, US, ES, FR and UK.
Every control retains a named manual evidence gap. Evidence is generated from persisted policy
decisions, incidents, executed red-team runs, model verification results and clinician reviews.
The export includes UTC time, unique package ID, references and SHA-256 of canonical JSON before
the sha256 field is inserted. The package hash is not a digital signature or external timestamp.

GAP means no linked runtime artifact. PARTIAL means an observed technical behavior is linked,
while broader coverage/manual review is incomplete. The prototype conservatively does not
issue whole-control EVIDENCED or legally NOT_APPLICABLE conclusions. Empty runs cannot show
compliance. A historic passing verification is historic evidence, not a promise that an artifact
has remained unchanged; rerun verification before release. Do not infer jurisdiction eligibility
from a selected dashboard filter. Business-line filters express assessment scope, not approval.
