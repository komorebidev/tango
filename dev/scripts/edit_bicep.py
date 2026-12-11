p='flask.bicep'; s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,a[:60]; s=s.replace(a,b)
R("""// @description('Application (client) ID of the Entra app registration.')
// param entraClientId string
// @description('Tenant ID of the Entra directory.')
// param entraTenantId string""","""@description('Key vault that holds the secrets (see keyvault.bicep).')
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
param authIssuer string = ''""")
R("""var storageAccountName = 'tangodata${suffix}'""","""var storageAccountName = 'tangodata${suffix}'
var signInConfigured = !empty(authClientId) && !empty(authIssuer)
// Secrets come from Key Vault; the vault keeps them when this Bicep is deployed again.
var kv = '@Microsoft.KeyVault(VaultName=${keyVaultName};SecretName='""")
R("""        {
          name: 'GITHUB_TOKEN'
          value: ''
        }
        {
          name: 'CLOUDFLARE_ACCOUNT_ID'
          value: ''
        }
        {
          name: 'CLOUDFLARE_API_TOKEN'
          value: ''
        }""","""        {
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
        }""")
R("""    globalValidation: {
      requireAuthentication: false
      unauthenticatedClientAction: 'AllowAnonymous'
    }
    /*
    identityProviders: {
      azureActiveDirectory: {
        enabled: true
        registration: {
          openIdIssuer: 'https://login.microsoftonline.com/${entraTenantId}/v2.0'
          clientId: entraClientId
        }
        validation: {
          allowedAudiences: [
            entraClientId
          ]
        }
      }
    }
    */
    login: {
      tokenStore: {
        enabled: false
      }
    }""","""    // Sign-in is offered but not forced at Azure's door: Tango itself sends people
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
    }""")
open(p,'w').write(s)

p='main.bicep'; s=open(p).read()
R("""// @description('Application (client) ID of the Entra app registration.')
// param entraClientId string
// @description('Tenant ID of the Entra directory.')
// param entraTenantId string""","""@description('Turn on accounts once sign-in is set up (setup-accounts.ps1 decides this).')
param accountsEnabled bool = false
@description('Owner email: their first sign-in copies the GitHub decks into their account.')
param ownerEmail string = ''
@description('Other emails allowed to use Tango, comma-separated.')
param allowedEmails string = ''
@description('Client ID of the sign-in app registration in the External ID tenant.')
param authClientId string = ''
@description('OpenID issuer of the External ID user flow.')
param authIssuer string = ''
@description('Object ID of the person deploying, so they may write Key Vault secrets.')
param adminPrincipalId string = ''""")
R("""var modelDeploymentName = 'gpt-5-mini'""","""var modelDeploymentName = 'gpt-5-mini'
var keyVaultName = 'tangokv-${suffix}'
var cosmosTableEndpoint = 'https://tangocosmos-${suffix}.table.cosmos.azure.com:443/'""")
R("""// entraClientId: entraClientId
// entraTenantId: entraTenantId
    location: location""","""    location: location
    keyVaultName: keyVaultName
    cosmosTableEndpoint: cosmosTableEndpoint
    accountsEnabled: accountsEnabled
    ownerEmail: ownerEmail
    allowedEmails: allowedEmails
    authClientId: authClientId
    authIssuer: authIssuer""")
R("""output resourceGroupName string = rg.name""","""module cosmos './cosmos.bicep' = {
  scope: rg
  name: 'cosmos-deployment'
  params: {
    location: location
    suffix: suffix
    webAppPrincipalId: flask.outputs.webAppPrincipalId
  }
}
module keyVault './keyvault.bicep' = {
  scope: rg
  name: 'keyvault-deployment'
  params: {
    location: location
    suffix: suffix
    webAppPrincipalId: flask.outputs.webAppPrincipalId
    adminPrincipalId: adminPrincipalId
  }
}
output resourceGroupName string = rg.name""")
R("""output aiModelDeploymentName string = aiFoundry.outputs.modelDeploymentName""","""output aiModelDeploymentName string = aiFoundry.outputs.modelDeploymentName
output keyVaultName string = keyVault.outputs.vaultName
output cosmosAccountName string = cosmos.outputs.accountName""")
open(p,'w').write(s)
