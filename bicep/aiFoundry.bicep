targetScope = 'resourceGroup'
@description('Principal ID of the Flask App Service managed identity.')
param webAppPrincipalId string
@description('Azure region for the AI Services resource.')
param location string
@description('Name of the Azure AI Services resource, defined in main.bicep.')
param aiServiceName string
@description('Name of the GPT model deployment, defined in main.bicep.')
param modelDeploymentName string
resource aiService 'Microsoft.CognitiveServices/accounts@2024-10-01' = {
  name: aiServiceName
  location: location
  kind: 'AIServices'
  sku: {
    name: 'S0'
  }
  properties: {
    customSubDomainName: aiServiceName
    publicNetworkAccess: 'Enabled'
  }
}
resource gptDeployment 'Microsoft.CognitiveServices/accounts/deployments@2024-10-01' = {
  parent: aiService
  name: modelDeploymentName
  sku: {
    name: 'GlobalStandard'
    capacity: 1
  }
  properties: {
    model: {
      format: 'OpenAI'
      name: 'gpt-5-mini'
      version: '2025-08-07'
    }
  }
}
resource inferenceRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(aiService.id, webAppPrincipalId, '5e0bd9bd-7b93-4f28-af87-19fc36ad61bd')
  scope: aiService
  properties: {
    principalId: webAppPrincipalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '5e0bd9bd-7b93-4f28-af87-19fc36ad61bd')
  }
}
output aiServiceName string = aiService.name
output aiEndpoint string = aiService.properties.endpoint
output modelDeploymentName string = gptDeployment.name