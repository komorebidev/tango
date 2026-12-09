targetScope = 'resourceGroup'
@description('Azure region for the web app.')
param location string
@description('Suffix derived from the subscription ID.')
param suffix string
@description('Resource ID of the App Service Plan.')
param appServicePlanId string
@description('Azure AI Services resource name.')
param aiServiceName string
@description('Azure model deployment name.')
param modelDeploymentName string
@description('Key vault that holds the secrets (see keyvault.bicep).')
param keyVaultName string
@description('Cosmos DB for Table endpoint for decks and words (see cosmos.bicep).')
param cosmosTableEndpoint string
@description('Turn on accounts (sign-in, private decks, synced progress).')
param accountsEnabled bool = false
@description('Email of the owner: their first sign-in copies the GitHub decks into their account.')
param ownerEmail string = ''
@description('Other emails allowed to use Tango, comma-separated.')
param allowedEmails string = ''
@description('Client ID of the sign-in app registration in the External ID tenant. Empty = sign-in off.')
param authClientId string = ''
@description('OpenID issuer of the External ID user flow, e.g. https://<subdomain>.ciamlogin.com/<tenant-id>/v2.0')
param authIssuer string = ''
var webAppName = 'tangoapp-${suffix}'
var storageAccountName = 'tangodata${suffix}'
var signInConfigured = !empty(authClientId) && !empty(authIssuer)
// Secrets come from Key Vault; the vault keeps them when this Bicep is deployed again.
var kv = '@Microsoft.KeyVault(VaultName=${keyVaultName};SecretName='
resource webApp 'Microsoft.Web/sites@2024-04-01' = {
  name: webAppName
  location: location
  // Lets .github/workflows/deploy.yml find this app, whatever its name or resource group.
  tags: {
    'github-repo': 'komorebidev/tango'
    'github-app-dir': 'tangoapp'
  }
  kind: 'app,linux'
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    httpsOnly: true
    serverFarmId: appServicePlanId
    reserved: true
    siteConfig: {
      linuxFxVersion: 'PYTHON|3.12'
      alwaysOn: false
      appCommandLine: 'gunicorn --bind=0.0.0.0:8000 --timeout 600 app:app'
      ftpsState: 'Disabled'
      minTlsVersion: '1.2'
      appSettings: [
        {
          name: 'GITHUB_REPOSITORY'
          value: 'komorebidev/tango'
        }
        {
          name: 'GITHUB_BRANCH'
          value: 'main'
          }
        {
          name: 'GITHUB_DB_PATH'
          value: 'db.json'
          }
        {
          name: 'SCM_DO_BUILD_DURING_DEPLOYMENT'
          value: 'true'
        }
        {
          name: 'PYTHONUNBUFFERED'
          value: '1'
        }
        {
          name: 'GITHUB_TOKEN'
          value: '${kv}github-token)'
        }
        {
          name: 'CLOUDFLARE_ACCOUNT_ID'
          value: '${kv}cloudflare-account-id)'
        }
        {
          name: 'CLOUDFLARE_API_TOKEN'
          value: '${kv}cloudflare-api-token)'
        }
        {
          name: 'MICROSOFT_PROVIDER_AUTHENTICATION_SECRET'
          value: '${kv}auth-client-secret)'
        }
        {
          name: 'COSMOS_TABLE_ENDPOINT'
          value: cosmosTableEndpoint
        }
        {
          name: 'ACCOUNTS_ENABLED'
          value: (accountsEnabled && signInConfigured) ? 'true' : 'false'
        }
        {
          name: 'OWNER_EMAIL'
          value: ownerEmail
        }
        {
          name: 'ALLOWED_EMAILS'
          value: allowedEmails
        }
        {
          name: 'AZURE_AI_ENDPOINT'
          value: 'https://${aiServiceName}.cognitiveservices.azure.com/'
        }
        {
          name: 'AZURE_AI_DEPLOYMENT'
          value: modelDeploymentName
        }
        {
          name: 'AZURE_STORAGE_ACCOUNT_URL'
          value: 'https://${storageAccountName}.blob.${environment().suffixes.storage}'
        }
        {
          name: 'AZURE_STORAGE_CONTAINER_NAME'
          value: 'tango-data'
        }
      ]
    }
  }
}
resource webAppAuth 'Microsoft.Web/sites/config@2024-04-01' = {
  parent: webApp
  name: 'authsettingsV2'
  properties: {
    platform: {
      enabled: true
      runtimeVersion: '~1'
    }
    // Sign-in is offered but not forced at Azure's door: Tango itself sends people
    // to /login, so the offline copy of the app still opens with no signal.
    globalValidation: {
      requireAuthentication: false
      unauthenticatedClientAction: 'AllowAnonymous'
    }
    identityProviders: signInConfigured ? {
      azureActiveDirectory: {
        enabled: true
        registration: {
          openIdIssuer: authIssuer
          clientId: authClientId
          clientSecretSettingName: 'MICROSOFT_PROVIDER_AUTHENTICATION_SECRET'
        }
        validation: {
          allowedAudiences: [
            'api://${authClientId}'
            authClientId
          ]
        }
        login: {
          loginParameters: [
            'scope=openid profile email offline_access'
          ]
        }
      }
    } : {}
    login: {
      tokenStore: {
        enabled: signInConfigured
      }
      // Stay signed in on each device for 90 days.
      cookieExpiration: {
        convention: 'FixedTime'
        timeToExpiration: '90.00:00:00'
      }
      preserveUrlFragmentsForLogins: true
    }
  }
}
output webAppName string = webApp.name
output webAppUrl string = 'https://${webApp.properties.defaultHostName}'
output webAppHostName string = webApp.properties.defaultHostName
output webAppPrincipalId string = webApp.identity.principalId