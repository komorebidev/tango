<#
  One-time setup so GitHub can deploy a Flask app to Azure App Service.
  Run once per repo, in PowerShell, signed in with `az login`.

  Example (Tango):
    .\setup-github-deploy.ps1 -Repo komorebidev/tango -ResourceGroup tango-d3c0 -WebApp tangoapp-d3c0 -AppDir tangoapp

  What it does:
   1. Creates (once per subscription) a sign-in called "github-deploy" that is
      allowed to deploy web apps in this subscription — nothing else.
   2. Lets that sign-in be used by this repo's main branch only.
   3. Tags the web app with github-repo (and github-app-dir) so the workflow
      can find it, whatever its name or resource group.
   4. Saves the three AZURE_* secrets in the repo (with the GitHub CLI, if you
      have it) or prints them for you to add by hand.
#>
param(
  [Parameter(Mandatory)] [string] $Repo,           # owner/name on GitHub
  [Parameter(Mandatory)] [string] $ResourceGroup,  # where the web app is now
  [Parameter(Mandatory)] [string] $WebApp,         # the web app's name now
  [string] $AppDir = ""                            # folder with app.py, if the repo has more than one
)
$ErrorActionPreference = "Stop"

$subId  = az account show --query id --output tsv
$tenant = az account show --query tenantId --output tsv

# 1. Shared deploy identity (reused by every repo)
$appId = az ad app list --display-name "github-deploy" --query "[0].appId" --output tsv
if (-not $appId) {
  $appId = az ad app create --display-name "github-deploy" --query appId --output tsv
  az ad sp create --id $appId | Out-Null
  Write-Host "Created the github-deploy sign-in."
}
$scope = "/subscriptions/$subId"
$hasRole = az role assignment list --assignee $appId --role "Website Contributor" --scope $scope --query "length(@)" --output tsv
if ($hasRole -eq "0") {
  az role assignment create --assignee $appId --role "Website Contributor" --scope $scope | Out-Null
  Write-Host "Allowed github-deploy to deploy web apps in this subscription."
}

# 2. Trust this repo's main branch.
# GitHub identifies a workflow either by name (repo:owner/repo:...) or, for repos
# created after July 15 2026 or that opted in, by name plus permanent IDs
# (repo:owner@123/repo@456:...). Trust both so either format works.
if (Get-Command gh -ErrorAction SilentlyContinue) {
  $info = gh api "repos/$Repo" | ConvertFrom-Json
} else {
  $info = Invoke-RestMethod "https://api.github.com/repos/$Repo"
}
$owner, $name = $Repo.Split("/")
$subjects = @{
  ("gh-" + $Repo.Replace("/", "-")).ToLower()                 = "repo:${Repo}:ref:refs/heads/main"
  ("gh-" + $Repo.Replace("/", "-") + "-immutable").ToLower()  = "repo:${owner}@$($info.owner.id)/${name}@$($info.id):ref:refs/heads/main"
}
foreach ($credName in $subjects.Keys) {
  $existing = az ad app federated-credential list --id $appId --query "[?name=='$credName'] | length(@)" --output tsv
  if ($existing -eq "0") {
    $cred = @{
      name      = $credName
      issuer    = "https://token.actions.githubusercontent.com"
      subject   = $subjects[$credName]
      audiences = @("api://AzureADTokenExchange")
    } | ConvertTo-Json
    $credFile = New-TemporaryFile
    Set-Content -Path $credFile -Value $cred
    az ad app federated-credential create --id $appId --parameters "@$credFile" | Out-Null
    Remove-Item $credFile
    Write-Host "Trusted $($subjects[$credName])"
  }
}

# 3. Tag the web app so the workflow can find it
$webId = az webapp show --resource-group $ResourceGroup --name $WebApp --query id --output tsv
$tags = @("github-repo=$Repo")
if ($AppDir) { $tags += "github-app-dir=$AppDir" }
az tag update --resource-id $webId --operation Merge --tags $tags | Out-Null
Write-Host "Tagged $WebApp with $($tags -join ', ')."

# 4. Repo secrets
$saved = $false
if (Get-Command gh -ErrorAction SilentlyContinue) {
  $saved = $true
  gh secret set AZURE_CLIENT_ID       --repo $Repo --body $appId;  if ($LASTEXITCODE -ne 0) { $saved = $false }
  gh secret set AZURE_TENANT_ID       --repo $Repo --body $tenant; if ($LASTEXITCODE -ne 0) { $saved = $false }
  gh secret set AZURE_SUBSCRIPTION_ID --repo $Repo --body $subId;  if ($LASTEXITCODE -ne 0) { $saved = $false }
}
if ($saved) {
  Write-Host "Saved the AZURE_* secrets in $Repo."
} else {
  if (Get-Command gh -ErrorAction SilentlyContinue) {
    Write-Host "The GitHub CLI could not save the secrets (its sign-in may not be allowed to manage secrets)."
  }
  Write-Host ""
  Write-Host "Add these in GitHub: $Repo > Settings > Secrets and variables > Actions > New repository secret"
  Write-Host "  AZURE_CLIENT_ID       = $appId"
  Write-Host "  AZURE_TENANT_ID       = $tenant"
  Write-Host "  AZURE_SUBSCRIPTION_ID = $subId"
}
Write-Host ""
Write-Host "Done. Copy .github/workflows/deploy.yml into $Repo and push to main."
