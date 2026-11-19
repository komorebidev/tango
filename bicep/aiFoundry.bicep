targetScope = 'resourceGroup'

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
    capacity: 50
  }
  properties: {
    model: {
      format: 'OpenAI'
      name: 'gpt-5.6-luna'
      version: '2026-07-09'
    }
  }
}

output aiServiceName string = aiService.name
output aiEndpoint string = aiService.properties.endpoint
output modelDeploymentName string = gptDeployment.name