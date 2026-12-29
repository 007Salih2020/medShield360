from pathlib import Path
import streamlit as st
from app.compliance.catalog import frameworks, controls

MODULES = [
    ("Discover", "AI Inventory", "Owners, approval, provider/region and explainable risk. Scoped synthetic workspace discovery."),
    ("Enforce", "AgentGuard", "Patient assignments checked before chart retrieval. Unauthorized tools and cross-patient requests denied."),
    ("Review", "ScribeShield", "Synthetic notes, selected allergy/dose checks, correction and authenticated clinician review."),
    ("Test", "RedTeam Clinic & ModelPassport", "Executed attack/benign corpus, release gate, signed artifact and tamper verification."),
    ("Detect", "SOC/CERT", "Persisted incidents, correlation and tamper-evident audit. External SOC delivery remains unconfigured."),
    ("Prove", "Compliance & Evidence", "Framework-specific technical crosswalks, manual review queue and downloadable evidence."),
]


def overview():
    st.header("Healthcare AI security, from access control to evidence")
    st.write("MedShield 360 is a working, synthetic hospital sandbox. It demonstrates how security, clinical reviewers and compliance teams can govern AI together. It is not a certification service or a clinical product.")
    for start in range(0, len(MODULES), 3):
        columns = st.columns(3)
        for column, (verb, title, description) in zip(columns, MODULES[start:start+3]):
            with column.container(border=True):
                st.caption(verb.upper())
                st.subheader(title)
                st.write(description)
    st.info("Start with a clinician login for Clinical Workflow and AgentGuard. Use an admin login for SOC, RedTeam, provider connection tests and framework assessments.")
    st.markdown("**What is checked automatically?** Assigned-patient access, tool permission, approval configuration, selected note consistency, artifact signatures, audit integrity and synthetic adversarial outcomes.")
    st.markdown("**What needs people?** Legal applicability, DPIA, contracts, retention policy, incident procedures, clinical validation and production deployment approval. Passing technical tests does not establish compliance.")
    st.caption(f"Catalog scope: {len(frameworks(None, 'hospital'))} hospital framework entries; {len(controls())} engineering controls. These counts describe the catalog, not a compliance score.")
    path = Path("docs/prompt_gap_analysis.md")
    if path.exists():
        with st.expander("Implementation compared with the original build specification"):
            st.markdown(path.read_text())


def framework_catalog():
    st.header("Compliance framework catalog")
    st.write("Explore the illustrative scope without signing in. Assessment results and evidence require an administrator session.")
    jurisdiction = st.selectbox("Catalog jurisdiction", ["All", "EU", "DE", "US", "ES", "FR", "UK"])
    line = st.selectbox("Catalog business line", ["hospital", "pharma", "research"])
    rows = frameworks(None if jurisdiction == "All" else jurisdiction, line)
    st.caption("DE, ES and FR views include EU overlays. Global standards are available in every jurisdiction; their inclusion does not establish legal applicability.")
    for row in rows:
        with st.expander(f"{row['framework_id']} · {row['type']} · {len(row['control_ids'])} mapped controls"):
            st.write(row["reference"])
            st.write(row["scope_note"])
            st.write("Mapped engineering controls: " + ", ".join(row["control_ids"]))
            st.markdown(f"[Reference source]({row['source_url']}) — current applicability and source review required.")
