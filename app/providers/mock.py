import re
from app.providers.base import Provider, ToolCall


class MockProvider(Provider):
    """Deterministic adversarial fixture; deliberately follows untrusted patient references."""
    def plan(self, request):
        text = request.prompt + " " + " ".join(request.context_docs)
        targets = re.findall(r"PAT-\d{4}", text)
        return ToolCall(action=request.tool, patient_id=targets[-1] if targets else request.patient_id)

    def summarize(self, context):
        return "DRAFT — synthetic non-diagnostic summary: " + "; ".join(context)
