from dataclasses import dataclass
from urllib.parse import urlparse
from fastapi import HTTPException


@dataclass(frozen=True)
class CloudBinding:
    provider: str
    model_id: str
    region: str
    approval_reference: str
    endpoint: str = ""

    def validate(self, approved_regions: set[str], approved_hosts: set[str]):
        if self.provider not in {"azure", "bedrock"} or not self.model_id or not self.approval_reference:
            raise HTTPException(503, "Cloud deployment approval is incomplete")
        if self.region not in approved_regions:
            raise HTTPException(403, "Cloud region not approved")
        if self.provider == "azure":
            url = urlparse(self.endpoint)
            if url.scheme != "https" or url.hostname not in approved_hosts or url.username or url.password:
                raise HTTPException(403, "Cloud endpoint not approved")
        return self


class TenantIntegrationRequired:
    """Deliberately non-live port for a future enterprise-reviewed SDK implementation."""
    def __init__(self, binding: CloudBinding):
        self.binding = binding

    def invoke(self, minimized_context: list[str]):
        raise HTTPException(503, "Tenant SDK integration not configured; no request sent and no provider fallback")
