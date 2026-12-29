from pydantic import AliasChoices, Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_env: str = "sandbox"
    provider_mode: str = "mock"
    policy_mode: str = "mock"
    database_url: str = "sqlite:///./data/medshield360.db"
    opa_url: str = "http://localhost:8181"
    data_dir: str = "data"
    cloud_approved_providers: str = ""
    cloud_approval_reference: str = ""
    allowed_cloud_regions: str = "germanywestcentral,westeurope,eu-central-1"
    azure_openai_endpoint: str = ""
    azure_openai_deployment: str = ""
    azure_openai_api_version: str = ""
    azure_openai_region: str = ""
    azure_allowed_hosts: str = ""
    azure_auth_mode: str = "auto"
    azure_tenant_id: str = ""
    azure_client_id: str = ""
    azure_subscription_id: str = ""
    enable_bedrock: bool = False
    enable_bedrock_discovery: bool = False
    bedrock_region: str = ""
    aws_region: str = ""
    aws_profile: str = ""
    bedrock_model_id: str = ""
    bedrock_endpoint: str = ""
    bedrock_auth_mode: str = "auto"
    azure_openai_api_key: SecretStr = Field(default=SecretStr(""), validation_alias=AliasChoices("AZURE_OPENAI_API_KEY", "AZURE_OPENAI_KEY", "azure_openai_api_key"))
    azure_client_secret: SecretStr = SecretStr("")
    aws_bearer_token_bedrock: SecretStr = SecretStr("")
    aws_access_key_id: SecretStr = SecretStr("")
    aws_secret_access_key: SecretStr = SecretStr("")
    aws_session_token: SecretStr = SecretStr("")
    azure_openai_key: SecretStr = SecretStr("")

    @model_validator(mode="after")
    def resolve_key_alias(self):
        if not self.azure_openai_api_key.get_secret_value():
            self.azure_openai_api_key = self.azure_openai_key
        return self
