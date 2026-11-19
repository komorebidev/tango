targetScope = 'resourceGroup'

@description('Azure region for the AI Services resource.')
param location string

@description('Name of the Azure AI Services resource, defined in main.bicep.')
param aiServiceName string

@description('Name of the Qwen model deployment, defined in main.bicep.')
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

resource qwenDeployment 'Microsoft.CognitiveServices/accounts/deployments@2024-10-01' = {
  parent: aiService
  name: modelDeploymentName
  sku: {
    name: 'GlobalStandard'
    capacity: 50
  }
  properties: {
    model: {
      format: 'Alibaba'
      name: 'qwen3-32b'
      version: '1'
    }
  }
}

output aiServiceName string = aiService.name
output aiEndpoint string = aiService.properties.endpoint
output modelDeploymentName string = qwenDeployment.name