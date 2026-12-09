targetScope = 'subscription'
@description('Azure region for the resource group and application.')
param location string = 'japaneast'
@description('Turn on accounts once sign-in is set up (setup-accounts.ps1 decides this).')
param accountsEnabled bool = false
@description('Owner email: their first sign-in copies the GitHub decks into their account.')
param ownerEmail string = ''
@description('Other emails allowed to use Tango, comma-separated (invite mode only).')
param allowedEmails string = ''
@description('open = anyone who signs up gets a Tango profile; invite = owner + allowedEmails only.')
@allowed([
  'open'
  'invite'
])
param accountsSignupMode string = 'open'
@description('Client ID of the sign-in app registration in the External ID tenant.')
param authClientId string = ''
@description('OpenID issuer of the External ID user flow.')
param authIssuer string = ''
@description('Sign in with a client secret (recommended). false = no secret. FUTURE WORK: see ACCOUNTS-SETUP.md.')
param authUseClientSecret bool = false
@description('Object ID of the person deploying, so they may write Key Vault secrets.')
param adminPrincipalId string = ''
var suffix = substring(subscription().id, length(subscription().id) - 4, 4)
var resourceGroupName = 'tango-${suffix}'
var aiServiceName = 'tangoai-${suffix}'
var modelDeploymentName = 'gpt-5-mini'
var keyVaultName = 'tangokv-${suffix}'
var cosmosTableEndpoint = 'https://tangocosmos-${suffix}.table.cosmos.azure.com:443/'
resource rg 'Microsoft.Resources/resourceGroups@2024-03-01' = {
  name: resourceGroupName
  location: location
}
module servicePlan './serviceplan.bicep' = {
  scope: rg
  name: 'serviceplan-deployment'
  params: {
    location: location
    suffix: suffix
  }
}
module flask './flask.bicep' = {
  scope: rg
  name: 'flask-deployment'
  params: {
    location: location
    keyVaultName: keyVaultName
    cosmosTableEndpoint: cosmosTableEndpoint
    accountsEnabled: accountsEnabled
    ownerEmail: ownerEmail
    allowedEmails: allowedEmails
    accountsSignupMode: accountsSignupMode
    authClientId: authClientId
    authIssuer: authIssuer
    authUseClientSecret: authUseClientSecret
    suffix: suffix
    appServicePlanId: servicePlan.outputs.appServicePlanId
    aiServiceName: aiServiceName
    modelDeploymentName: modelDeploymentName
  }
}
module aiFoundry './aiFoundry.bicep' = {
  scope: rg
  name: 'ai-foundry-deployment'
  params: {
    location: location
    aiServiceName: aiServiceName
    modelDeploymentName: modelDeploymentName
    webAppPrincipalId: flask.outputs.webAppPrincipalId
  }
}
module blob './blob.bicep' = {
  scope: rg
  name: 'blob-deployment'
  params: {
    location: location
    suffix: suffix
    webAppPrincipalId: flask.outputs.webAppPrincipalId
  }
}
module cosmos './cosmos.bicep' = {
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
output resourceGroupName string = rg.name
output webAppName string = flask.outputs.webAppName
output webAppUrl string = flask.outputs.webAppUrl
output storageAccountName string = blob.outputs.storageAccountName
output storageAccountUrl string = blob.outputs.storageAccountUrl
output storageContainerName string = blob.outputs.containerName
output aiServiceName string = aiFoundry.outputs.aiServiceName
output aiEndpoint string = aiFoundry.outputs.aiEndpoint
output aiModelDeploymentName string = aiFoundry.outputs.modelDeploymentName
output keyVaultName string = keyVault.outputs.vaultName
output cosmosAccountName string = cosmos.outputs.accountName