from pathlib import Path

ROOT = Path("fixtures/demo_workspace")
MARKERS = ("openai", "boto3", "langchain", "transformers")


def discover():
    findings = []
    for path in sorted(ROOT.rglob("*"))[:100]:
        if path.is_symlink() or not path.is_file() or path.suffix not in {".txt", ".py", ".toml"}:
            continue
        if not path.resolve().is_relative_to(ROOT.resolve()) or path.stat().st_size > 100_000:
            continue
        text = path.read_text(errors="replace").lower()
        markers = [marker for marker in MARKERS if marker in text]
        if markers:
            findings.append(dict(path=str(path.relative_to(ROOT)), sdk_markers=markers,
                                 status="SIMULATED_SHADOW_AI_HINT", requires_owner_review=True))
    return {"scope": str(ROOT), "findings": findings, "method": "Marker scan of fixed synthetic demo workspace only"}
