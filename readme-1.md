




# POC-Innovation

Subscription ID:3c31025e-bee4-4e89-9b66-5b0413992606

# Innovation-Control

Subscription ID: 27320543-d2ea-4fd5-b361-0145cc56934b
# 

AZURE_TENANT_ID=e2e605ca-a105-4b19-bcb9-5b1ca2d5ce71
AZURE_CLIENT_ID=5348cca8-8058-4418-a169-4453c7dc05b8
AZURE_CLIENT_SECRET=${AZURE_CLIENT_SECRET}
AZURE_SUBSCRIPTION_ID=27320543-d2ea-4fd5-b361-0145cc56934b


# # #


# Activate the virtual environment
 
source venv/bin/activate

#  clear cache 

streamlit cache clear

# 
az login --use-device-code
# Cloud Innovation Sandbox
az login --tenant e2e605ca-a105-4b19-bcb9-5b1ca2d5ce71




# # POC-Innovation Subscription
az login --tenant e2e605ca-a105-4b19-bcb9-5b1ca2d5ce71

# # # Innovation-Control
az login --tenant e2e605ca-a105-4b19-bcb9-5b1ca2d5ce71


az acr login --name xxx

az acr login -n xxx  --expose-token
 
# 
az acr update --name aircdcr.azurecr.io --admin-enabled true
#
az acr credential show --name aircdcr.azurecr.io


# build image
docker buildx build --no-cache --platform linux/amd64 -t raider-graph:v1  --load .

# tag image

docker tag raider-graph:v1  aircdcr.azurecr.io/raider-graph:v1

# push image

docker push aircdcr.azurecr.io/raider-graph:v1

# create app plan under security innovation subscription

az appservice plan create \                   
  --name raider-one-app-plan \
  --resource-group ai-rcdc \
  --sku P1V3 \
  --is-linux


# create webapp under security innovation subscription
  
 az webapp create \
  --name raider-graph \
  --resource-group ai-rcdc \
  --plan raider-one-app-plan \
  --deployment-container-image-name aircdcr.azurecr.io/raider-graph:v1

# configure webapp under security innovation subscription
az webapp config appsettings set \
  --name raider-graph:v1 \
  --resource-group ai-rcdc  \
  --settings \
    AZURE_OPENAI_API_KEY=${AZURE_OPENAI_API_KEY} \
    AZURE_OPENAI_ENDPOINT=https://ai-rcdc-raise-service.openai.azure.com \
    AZURE_API_VERSION=2025-03-01-preview
    DEPLOYMENT_NAME=ai-rcdc-threat-hunter-gpt-5
    MODEL_PROVIDER=azure \
    

# # #
# to find 
- It will show you the exact file + line number. Remove that statement.
- grep:

grep -RIn "Litellm"

grep -RIn "Malware Scanner (Cloud - Defender for Storage)" 


grep -RIn "Blob/SAS ready" 
 
 
grep -RIn "ai-rcdc-threat-hunter-gpt-5-chat" 


git lfs track "/Users/ersa3094/Documents/XDR-projects/rcdc-raider-platform/V1"
git lfs track "/Users/ersa3094/Documents/XDR-projects/rcdc-raider-platform/V2"
 

 
# # #. #
# Demo Deployment
# # # 

- Create demo deployment : web app

az webapp create \
  --name rcdc-raider-demo \
  --resource-group xxx \
  --plan xxx \
  --deployment-container-image-name aircdcr.azurecr.io/raider-graph:v1

 
 



# secret value 

az webapp config appsettings set -g "rg-rcdc-prod-raider" -n "rcdc-prod-raider"   --settings "MICROSOFT_PROVIDER_AUTHENTICATION_SECRET=$SECRET_VALUE"

# ## Remove app-level authorization blocker
az webapp auth update -g "rg-rcdc-prod-raider" -n "rcdc-prod-raider" --set \
properties.identityProviders.azureActiveDirectory.validation.defaultAuthorizationPolicy.al

# Verify config (optional but useful)
az webapp auth show -g "rg-rcdc-prod-raider" -n "rcdc-prod-raider"  --query "properties.identityProviders.azureActiveDirectory"   -o json

# Fix the issuer
 

az webapp auth update -g "rg-rcdc-prod-raider" -n "rcdc-prod-raider" --set properties.identityProviders.azureActiveDirectory.registration.openIdIssuer="https://login.microsoftonline.com/7aaf7bf3-bb47-4cc4-b7d5-f8b995dae51c/v2.0"

- Clear allowedApplications
az webapp auth update -g "rg-rcdc-prod-raider" -n "rcdc-prod-raider"--set properties.identityProviders.azureActiveDirectory.validation.defaultAuthorizationPolicy.allowedApplications=[]

- Restart
az webapp restart -g "$RG" -n "$APP"

# list the authentication

az webapp auth show -g "rg-rcdc-prod-raider" -n "rcdc-prod-raider" -o json > authsettingsV2.json


https://login.microsoftonline.com/7aaf7bf3-bb47-4cc4-b7d5-f8b995dae51c/v2.0


api://4a8f57b4-c4c9-4c66-b455-63031aca60e9


 



bash
# Update authentication settings with correct configuration
az webapp auth update \
  --resource-group rg-rcdc-prod-raider \
  --name rcdc-prod-raider \
  --enabled true \
  --action RedirectToLoginPage \
  --token-store true \
  --runtime-version "~1" \
  --aad-client-id "8d855073-fa06-4f1b-8840-8a5cb7861338" \
  --aad-client-secret "${AZURE_CLIENT_SECRET}" \
  --aad-token-issuer-url "https://login.microsoftonline.com/7aaf7bf3-bb47-4cc4-b7d5-f8b995dae51c/v2.0" \
  --aad-allowed-audiences "https://rcdc-prod-raider.azurewebsites.net" \
  --aad-allowed-audiences "8d855073-fa06-4f1b-8840-8a5cb7861338"





# Set your subscription
export SUBSCRIPTION_ID="27320543-d2ea-4fd5-b361-0145cc56934b"
az account set --subscription $SUBSCRIPTION_ID

# Create an App Registration
APP=$(az ad app create --display-name "NudgeBee Integration" --query appId -o tsv)

# Create a Service Principal for the app
SP_ID=$(az ad sp create --id $APP --query id -o tsv)

# Assign required roles at subscription scope
az role assignment create --assignee $SP_ID --role "Reader" --scope "/subscriptions/$SUBSCRIPTION_ID"
az role assignment create --assignee $SP_ID --role "Cost Management Reader" --scope "/subscriptions/$SUBSCRIPTION_ID"

# Create a client secret (save the output — it's shown only once)
az ad app credential reset --id $APP --display-name "nudgebee-secret" --query password -o tsv


# # # 

- connect to cluster, 
# Login to azure account
az login
# Set the cluster subscription
az account set --subscription 27320543-d2ea-4fd5-b361-0145cc56934b
# Download cluster credentials
az aks get-credentials --resource-group rg-nudgebee --name aks-nudgebee --overwrite-existing
# Use kubelogin plugin for authentication
kubelogin convert-kubeconfig -l azurecli



# # #. #
