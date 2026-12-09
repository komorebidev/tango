targetScope = 'resourceGroup'

@description('Azure region for the Cosmos DB account.')
param location string

@description('Suffix derived from the subscription ID.')
param suffix string

@description('Principal ID of the Tango App Service managed identity.')
param webAppPrincipalId string

// Decks, words and users for Tango accounts.
// Serverless: pay per request, nothing when idle. Continuous 7-day backup is free and
// lets any moment in the last 7 days be restored (into a new account).
var accountName = 'tangocosmos-${suffix}'
// Built-in "Cosmos DB Built-in Data Contributor" role for the Table API.
var dataContributorRoleId = '00000000-0000-0000-0000-000000000002'

resource account 'Microsoft.DocumentDB/databaseAccounts@2024-05-15' = {
  name: accountName
  location: location
  kind: 'GlobalDocumentDB'
  properties: {
    databaseAccountOfferType: 'Standard'
    locations: [
      {
        locationName: location
        failoverPriority: 0
        isZoneRedundant: false
      }
    ]
    consistencyPolicy: {
      defaultConsistencyLevel: 'Session'
    }
    capabilities: [
      { name: 'EnableTable' }
      { name: 'EnableServerless' }
    ]
    backupPolicy: {
      type: 'Continuous'
      continuousModeProperties: {
        tier: 'Continuous7Days'
      }
    }
    // Only Microsoft Entra sign-in (the app's managed identity): no account keys.
    disableLocalAuth: true
    minimalTlsVersion: 'Tls12'
    publicNetworkAccess: 'Enabled'
  }
}

resource usersTable 'Microsoft.DocumentDB/databaseAccounts/tables@2024-05-15' = {
  parent: account
  name: 'users'
  properties: {
    resource: { id: 'users' }
  }
}

resource decksTable 'Microsoft.DocumentDB/databaseAccounts/tables@2024-05-15' = {
  parent: account
  name: 'decks'
  properties: {
    resource: { id: 'decks' }
  }
}

resource wordsTable 'Microsoft.DocumentDB/databaseAccounts/tables@2024-05-15' = {
  parent: account
  name: 'words'
  properties: {
    resource: { id: 'words' }
  }
}

// Table RBAC needs a preview API newer than 2024-08-15 (2023-04-15 is rejected with BadRequest).
resource appDataAccess 'Microsoft.DocumentDB/databaseAccounts/tableRoleAssignments@2024-12-01-preview' = {
  parent: account
  name: guid(account.id, webAppPrincipalId, dataContributorRoleId)
  properties: {
    principalId: webAppPrincipalId
    roleDefinitionId: '${account.id}/tableRoleDefinitions/${dataContributorRoleId}'
    scope: account.id
  }
}

output accountName string = account.name
output tableEndpoint string = 'https://${account.name}.table.cosmos.azure.com:443/'
