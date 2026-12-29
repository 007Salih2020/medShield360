# Cloud integrations — implemented adapters, explicit approval

Azure and Bedrock adapters are implemented in `app/providers/live.py` and exercised with SDK/HTTP
mocks in `tests/test_frameworks_cloud.py`. That verifies local code paths, not tenant connectivity.
Actual successful connections appear only after an admin smoke test records LIVE_CALL_SUCCEEDED.
No cloud call is triggered by startup or a configuration-status request.

## Configure without exposing secrets

Keep credentials in `.env` (gitignored and excluded from the image). Compose passes them only to
the API service. Recreate API after changes: `docker compose up --build -d`. Existing keys are
never printed by the app. Do not paste cloud keys into the local demo login field.

Shared required settings:
- `CLOUD_APPROVED_PROVIDERS`: comma-separated providers approved for the synthetic sandbox (`azure`, `bedrock`).
- `CLOUD_APPROVAL_REFERENCE`: an actual recorded approval reference, not an automatic default.
- `ALLOWED_CLOUD_REGIONS`: explicit approved regions. Defaults are EU; no silent US exception.
- `PROVIDER_MODE`: `mock` by default; explicitly select `azure` or `bedrock` for cloud workflows.

### Azure

`AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_DEPLOYMENT`, `AZURE_OPENAI_API_VERSION`,
`AZURE_OPENAI_REGION`, and `AZURE_ALLOWED_HOSTS` (exact resource hostname, no wildcard) are required.
Only HTTPS standard `*.openai.azure.com` resource endpoints are accepted. Private DNS for that
resource is compatible; custom proxy hosts are intentionally unsupported.
`AZURE_OPENAI_API_KEY` and `AZURE_OPENAI_KEY` are supported; a nonempty primary key takes priority.
`AZURE_AUTH_MODE=key`, `entra` or `managed_identity` pins the method; `auto` prefers a configured
key, then a complete service principal. `entra` uses tenant/client/client-secret; `managed_identity`
uses ManagedIdentityCredential only. Subscription ID is not required for inference.

The SDK uses AzureOpenAI with configured API version/deployment and no retries/provider fallback.
See [Microsoft keyless authentication documentation](https://learn.microsoft.com/en-us/azure/developer/ai/keyless-connections)
and [the SDK's Azure client](https://github.com/openai/openai-python/blob/main/src/openai/lib/azure.py).
These references informed implementation; tenant API/model support must still be tested.

### Bedrock

Set `ENABLE_BEDROCK=true`, `BEDROCK_MODEL_ID` and `BEDROCK_REGION` (or `AWS_REGION`).
Leave `BEDROCK_ENDPOINT` empty; the literal `none` is normalized as no override. Custom endpoint
URLs are rejected. Regional endpoints are constructed by the server. Cross-region inference
profiles/ARNs are rejected pending destination-region policy; use an available direct regional model.
`BEDROCK_AUTH_MODE=auto` selects an available `AWS_BEARER_TOKEN_BEDROCK`, otherwise IAM.
`bearer` uses the HTTPS Converse API; `iam` uses boto3 Converse with a role/profile or explicit
access-key pair and optional session token. No fallback between credentials occurs after an error.
Account ID is not required for inference. Bedrock discovery flag is reserved: account inventory
and provisioning are not implemented or falsely reported as connected.

See [AWS API key usage](https://docs.aws.amazon.com/bedrock/latest/userguide/api-keys-use.html).
A configured region is not residency proof. Model availability, IAM and service quotas can still
cause a sanitized 502 response; no raw SDK error or credential is returned.

## Test and use

Admin UI → **Connections & status** shows exact missing settings and only non-secret metadata.
When ready, Test Azure/Test Bedrock sends one short fictional greeting prompt. Results retain
provider/model/region/time/latency/character count; generated output and credentials are not logged.
CLI equivalents: `make smoke-azure` and `make smoke-bedrock`. Exit 2 means configuration blocked or
upstream failed; it is never presented as a successful smoke test.

For patient workflows, also register an approved asset whose provider, region and model/deployment
match the configuration. The broker checks patient scope before retrieval and inference. The tool
planner is intentionally bounded/deterministic, even when the summary or note uses a real model.
No model receives a database handle or permission to modify medications. Output remains DRAFT.

## Unimplemented enterprise work

No actual Azure hosting, EHR, RAIDER/Sentinel connection, PostgreSQL migration or Terraform deployment
is included. Existing enterprise IAM, private networks, TLS, vaults, DPA/BAA review, retention and
backups are production prerequisites. LangChain is not needed for this bounded workflow; any future
orchestration framework must still route every tool through Broker.
