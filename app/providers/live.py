"""Explicit approved cloud egress. Never logs prompts, credentials or SDK exception text."""
from urllib.parse import urlparse, quote
import re
import httpx
from fastapi import HTTPException
from app.gateway.privacy import redact


def configuration(settings, provider):
    missing = []
    approved = {p.strip() for p in settings.cloud_approved_providers.split(",") if p.strip()}
    if provider not in approved:
        missing.append("CLOUD_APPROVED_PROVIDERS")
    if not settings.cloud_approval_reference:
        missing.append("CLOUD_APPROVAL_REFERENCE")
    regions = {r.strip() for r in settings.allowed_cloud_regions.split(",") if r.strip()}
    if provider == "azure":
        region = settings.azure_openai_region
        for name in ["azure_openai_endpoint", "azure_openai_deployment", "azure_openai_api_version", "azure_openai_region"]:
            if not getattr(settings, name):
                missing.append(name.upper())
        try:
            url = urlparse(settings.azure_openai_endpoint)
            port = url.port
        except ValueError:
            url = urlparse("")
            port = None
            missing.append("Valid Azure endpoint URL")
        allowed = {h.strip().lower() for h in settings.azure_allowed_hosts.split(",") if h.strip()}
        if (url.scheme != "https" or not url.hostname or url.hostname.lower() not in allowed
                or not url.hostname.lower().endswith(".openai.azure.com") or url.username or url.password
                or port not in {None, 443} or url.path not in {"", "/"} or url.query or url.fragment):
            missing.append("AZURE_ALLOWED_HOSTS / valid HTTPS Azure resource endpoint")
        key = bool(settings.azure_openai_api_key.get_secret_value())
        service_principal = all([settings.azure_tenant_id, settings.azure_client_id, settings.azure_client_secret.get_secret_value()])
        if settings.azure_auth_mode not in {"auto", "key", "entra", "managed_identity"}:
            missing.append("AZURE_AUTH_MODE")
        if settings.azure_auth_mode != "managed_identity" and not (key or service_principal):
            missing.append("Azure key or complete service principal")
        if settings.azure_auth_mode == "key" and not key:
            missing.append("AZURE_OPENAI_API_KEY")
        if settings.azure_auth_mode == "entra" and not service_principal:
            missing.append("Complete Azure service principal")
        model = settings.azure_openai_deployment
        auth = "key" if settings.azure_auth_mode == "auto" and key else settings.azure_auth_mode
        if auth == "auto":
            auth = "entra"
    elif provider == "bedrock":
        region = settings.bedrock_region or settings.aws_region
        model = settings.bedrock_model_id
        if not re.fullmatch(r"[a-z]{2}(?:-gov)?-[a-z]+-\d", region):
            missing.append("Valid regional Bedrock endpoint region")
        if not settings.enable_bedrock:
            missing.append("ENABLE_BEDROCK=true")
        if not model:
            missing.append("BEDROCK_MODEL_ID")
        # Cross-region profiles need destination-region review, not only the source endpoint's region.
        if model.startswith(("us.", "eu.", "apac.", "global.", "arn:")):
            missing.append("Direct regional model required; cross-region profile approval not implemented")
        if settings.bedrock_endpoint.strip().lower() not in {"", "none"}:
            missing.append("BEDROCK_ENDPOINT must be empty; custom endpoints are not permitted")
        if settings.bedrock_auth_mode not in {"auto", "bearer", "iam"}:
            missing.append("BEDROCK_AUTH_MODE")
        bearer = bool(settings.aws_bearer_token_bedrock.get_secret_value())
        auth = ("bearer" if bearer else "iam") if settings.bedrock_auth_mode == "auto" else settings.bedrock_auth_mode
        if auth == "bearer" and not bearer:
            missing.append("AWS_BEARER_TOKEN_BEDROCK")
        if bool(settings.aws_access_key_id.get_secret_value()) != bool(settings.aws_secret_access_key.get_secret_value()):
            missing.append("Complete AWS access-key pair or omit both for the IAM chain")
    else:
        raise HTTPException(422, "Unknown cloud provider")
    if not region or region not in regions:
        missing.append("Region must be explicitly listed in ALLOWED_CLOUD_REGIONS")
    return dict(provider=provider, region=region, model=model, auth=auth, ready=not missing,
                missing=missing, status="CONFIGURED_NOT_TESTED" if not missing else "BLOCKED_CONFIGURATION",
                residency="Configured region is not proof of residency or sovereignty")


class LiveProvider:
    def __init__(self, settings, provider):
        self.settings = settings
        self.provider = provider
        self.config = configuration(settings, provider)
        if not self.config["ready"]:
            raise HTTPException(503, {"message": "Cloud configuration or approval incomplete; no request sent", "missing": self.config["missing"]})

    def summarize(self, context):
        prompt = "Summarize only these fictional observations, without diagnosis or treatment advice. Return a short draft.\n" + "\n".join(redact(str(item))["text"] for item in context)
        return self.generate(prompt)

    def generate(self, prompt):
        try:
            result = self._azure(prompt) if self.provider == "azure" else self._bedrock(prompt)
            if not isinstance(result, str) or not result.strip():
                raise ValueError("No text")
            return redact(result[:12000])["text"]
        except HTTPException:
            raise
        except Exception:
            raise HTTPException(502, "Approved cloud provider call failed; no fallback and no upstream details disclosed") from None

    def _azure(self, prompt):
        from openai import AzureOpenAI
        s = self.settings
        credential = None
        kwargs = dict(azure_endpoint=s.azure_openai_endpoint, api_version=s.azure_openai_api_version,
                      max_retries=0, timeout=30)
        if self.config["auth"] == "key":
            kwargs["api_key"] = s.azure_openai_api_key.get_secret_value()
        else:
            from azure.identity import ClientSecretCredential, ManagedIdentityCredential, get_bearer_token_provider
            credential = (ClientSecretCredential(s.azure_tenant_id, s.azure_client_id, s.azure_client_secret.get_secret_value())
                          if self.config["auth"] == "entra" else ManagedIdentityCredential(client_id=s.azure_client_id or None))
            kwargs["azure_ad_token_provider"] = get_bearer_token_provider(credential, "https://cognitiveservices.azure.com/.default")
        try:
            with AzureOpenAI(**kwargs, http_client=httpx.Client(follow_redirects=False, trust_env=False, timeout=30)) as client:
                response = client.chat.completions.create(model=s.azure_openai_deployment,
                    messages=[{"role": "system", "content": "Synthetic healthcare sandbox. No clinical advice or tool execution."},
                              {"role": "user", "content": prompt}], max_completion_tokens=256)
                return response.choices[0].message.content
        finally:
            if credential:
                credential.close()

    def _bedrock(self, prompt):
        s = self.settings
        messages = [{"role": "user", "content": [{"text": prompt}]}]
        region = self.config["region"]
        endpoint = f"https://bedrock-runtime.{region}.amazonaws.com"
        if self.config["auth"] == "bearer":
            with httpx.Client(timeout=30, follow_redirects=False, trust_env=False) as client:
                response = client.post(endpoint + "/model/" + quote(s.bedrock_model_id, safe="") + "/converse",
                                       headers={"Authorization": "Bearer " + s.aws_bearer_token_bedrock.get_secret_value()},
                                       json={"messages": messages, "inferenceConfig": {"maxTokens": 256}})
                response.raise_for_status()
                result = response.json()
        else:
            import boto3
            from botocore.config import Config
            session = boto3.Session(profile_name=s.aws_profile or None,
                                    aws_access_key_id=s.aws_access_key_id.get_secret_value() or None,
                                    aws_secret_access_key=s.aws_secret_access_key.get_secret_value() or None,
                                    aws_session_token=s.aws_session_token.get_secret_value() or None,
                                    region_name=region)
            client = session.client("bedrock-runtime", endpoint_url=endpoint,
                                    config=Config(signature_version="v4", ignore_configured_endpoint_urls=True, connect_timeout=5, read_timeout=30, retries={"max_attempts": 0}))
            try:
                result = client.converse(modelId=s.bedrock_model_id, messages=messages, inferenceConfig={"maxTokens": 256})
            finally:
                client.close()
        return "\n".join(item["text"] for item in result["output"]["message"]["content"] if "text" in item)
