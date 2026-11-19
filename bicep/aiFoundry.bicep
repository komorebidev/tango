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
      name: 'gpt-4.1-mini'
      version: '2025-04-14'
    }
  }
}

output aiServiceName string = aiService.name
output aiEndpoint string = aiService.properties.endpoint
output modelDeploymentName string = gptDeployment.name