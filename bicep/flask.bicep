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
@description('Other emails allowed to use Tango, comma-separated. Only used when accountsSignupMode is invite.')
param allowedEmails string = ''
@description('open = anyone who signs up gets their own Tango profile. invite = only the owner and allowedEmails.')
@allowed([
  'open'
  'invite'
])
param accountsSignupMode string = 'open'
@description('Client ID of the sign-in app registration in the External ID tenant. Empty = sign-in off.')
param authClientId string = ''
@description('OpenID issuer of the External ID user flow, e.g. https://<subdomain>.ciamlogin.com/<tenant-id>/v2.0')
param authIssuer string = ''
// ⚠️ FUTURE WORK: sign-in currently runs WITHOUT a client secret (implicit / ID-token flow).
// Set this to true (and store the secret in Key Vault as auth-client-secret) to switch to
// the recommended code flow. See bicep/ACCOUNTS-SETUP.md → "Future work: client secret".
@description('Use a client secret for sign-in (recommended code flow). false = no secret, ID-token flow.')
param authUseClientSecret bool = false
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
      // Workers and threads are set in tangoapp/gunicorn.conf.py (1 worker, 4 threads), which gunicorn reads by itself.
      appCommandLine: 'gunicorn --bind=0.0.0.0:8000 --timeout 600 app:app'
      ftpsState: 'Disabled'
      minTlsVersion: '1.2'
      appSettings: concat([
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
          name: 'ACCOUNTS_SIGNUP_MODE'
          value: accountsSignupMode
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
      ], authUseClientSecret ? [
        {
          name: 'MICROSOFT_PROVIDER_AUTHENTICATION_SECRET'
          value: '${kv}auth-client-secret)'
        }
      ] : [])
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
        // ⚠️ FUTURE WORK: no clientSecretSettingName = no secret, ID-token (implicit) sign-in.
        registration: authUseClientSecret ? {
          openIdIssuer: authIssuer
          clientId: authClientId
          clientSecretSettingName: 'MICROSOFT_PROVIDER_AUTHENTICATION_SECRET'
        } : {
          openIdIssuer: authIssuer
          clientId: authClientId
        }
        validation: {
          allowedAudiences: [
            'api://${authClientId}'
            authClientId
          ]
        }
        login: {
          // 'profile' + the given_name optional claim on the app registration = first name for the splash.
          // 'email' + the email optional claim = the allowed-list check.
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