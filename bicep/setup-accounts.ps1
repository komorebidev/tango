<#
.SYNOPSIS
  Turns on Tango accounts: deploys the Bicep (Cosmos DB, Key Vault, sign-in settings)
  and moves the app's secrets into Key Vault without you retyping them.

.DESCRIPTION
  Run in Azure Cloud Shell (PowerShell), from this bicep folder:

    First time:
    ./setup-accounts.ps1 -OwnerEmail you@example.com -ClientId <Application (client) ID> -Issuer <issuer URL>

    Later runs remember the owner, client ID, issuer, sign-up mode and allowed list,
    so only pass what you want to change, e.g.:
    ./setup-accounts.ps1 -SignupMode InviteOnly -AllowedEmails "mum@example.com,dad@example.com"

  -ClientId and -Issuer come from the "Tango" app registration in your External ID
  tenant.

  !! FUTURE WORK: sign-in currently uses NO client secret (ID-token / implicit flow).
  !! To move to the recommended flow later, create a secret and run again with
  !! -UseClientSecret (it asks for the value) - see ACCOUNTS-SETUP.md.

  What it does, in this order (the order matters: the old Bicep blanked the secrets):
    1. Reads the current secret values from the web app's settings
       (GitHub token, Cloudflare ID and token, the sign-in client secret).
    2. Reads the sign-in settings you made in the portal (client ID and issuer).
    3. Deploys main.bicep. Secrets in the app settings become Key Vault references.
    4. Writes the saved values into the new Key Vault.
    5. Restarts the app.
  It also saves the sign-in client ID and issuer URL in Key Vault (auth-client-id,
  auth-issuer) and reads them from there next time.
  Values are only held in memory while it runs; nothing is written to a file or printed.

  Who can use Tango (-SignupMode):
    Open        anyone who signs up with an email code gets their own Tango profile
                (the default the first time).
    InviteOnly  only -OwnerEmail and -AllowedEmails; everyone else sees 招待されていません.
    (left out)  keeps whatever the app uses now.
  -AllowedEmails left out also keeps the current list.

  Safe to run again (for example to close sign-up with -SignupMode InviteOnly, to change
  the allowed emails, or after renewing the sign-in client secret: then add -NewClientSecret).
#>
param(
    [string]$OwnerEmail = "",
    [string]$AllowedEmails = "",
    [ValidateSet("Open", "InviteOnly", "Keep")][string]$SignupMode = "Keep",
    [string]$Location = "japaneast",
    [string]$ClientId = "",
    [string]$Issuer = "",
    [string]$NewClientSecret = "",
    # FUTURE WORK: sign-in runs without a client secret for now. Add -UseClientSecret to
    # switch to the recommended code flow (see ACCOUNTS-SETUP.md, "Future work").
    [switch]$UseClientSecret
)
$ErrorActionPreference = "Stop"

$subId = az account show --query id -o tsv
$suffix = $subId.Substring($subId.Length - 4)
$rg = "tango-$suffix"
$app = "tangoapp-$suffix"
$vault = "tangokv-$suffix"
Write-Host "Subscription suffix $suffix · web app $app · resource group $rg"

# 1. Current secrets (skip ones that are already Key Vault references).
$settings = az webapp config appsettings list -g $rg -n $app -o json | ConvertFrom-Json
function Get-Setting($name) {
    $item = $settings | Where-Object { $_.name -eq $name }
    if (-not $item) { return "" }
    $value = [string]$item.value
    if ($value.StartsWith("@Microsoft.KeyVault")) { return "" }
    return $value
}
$secrets = [ordered]@{
    "github-token"          = Get-Setting "GITHUB_TOKEN"
    "cloudflare-account-id" = Get-Setting "CLOUDFLARE_ACCOUNT_ID"
    "cloudflare-api-token"  = Get-Setting "CLOUDFLARE_API_TOKEN"
    "auth-client-secret"    = Get-Setting "MICROSOFT_PROVIDER_AUTHENTICATION_SECRET"
}
if ($NewClientSecret) { $secrets["auth-client-secret"] = $NewClientSecret }

function Get-PlainSetting($name) {
    $item = $settings | Where-Object { $_.name -eq $name }
    if ($item) { return [string]$item.value } else { return "" }
}
# Owner, sign-up mode and allowed list: keep what the app uses now unless given.
if (-not $OwnerEmail) { $OwnerEmail = (Get-PlainSetting "OWNER_EMAIL") }
if (-not $OwnerEmail) { throw "First run: add -OwnerEmail you@example.com" }
Write-Host "Owner: $OwnerEmail"
$signupMode = switch ($SignupMode) {
    "Open"       { "open" }
    "InviteOnly" { "invite" }
    default      { if ((Get-PlainSetting "ACCOUNTS_SIGNUP_MODE") -eq "invite") { "invite" } else { "open" } }
}
if (-not $PSBoundParameters.ContainsKey("AllowedEmails")) { $AllowedEmails = Get-PlainSetting "ALLOWED_EMAILS" }
if ($signupMode -eq "open") {
    Write-Host "Sign-up: OPEN (anyone who signs up gets their own Tango profile)" -ForegroundColor Yellow
} else {
    Write-Host "Sign-up: INVITE ONLY (owner + allowed emails: $AllowedEmails)"
}
foreach ($key in $secrets.Keys) {
    $state = if ($secrets[$key]) { "found" } else { "not in app settings (kept as is in Key Vault)" }
    Write-Host "  $key : $state"
}

# 2. Sign-in settings: from -ClientId/-Issuer, else Key Vault (auth-client-id, auth-issuer),
# else what is already on the app. They are saved to Key Vault in step 4 every run.
# (PowerShell names ignore case, so the working copies are called $signin*.)
$signinClientId = $ClientId
$signinIssuer = $Issuer.TrimEnd("/")
function Get-VaultValue($name) {
    try {
        $value = az keyvault secret show --vault-name $vault --name $name --query value -o tsv 2>$null
        if ($LASTEXITCODE -eq 0 -and $value) { return ([string]$value).Trim() }
    } catch {}
    return ""
}
if (-not $signinClientId) { $signinClientId = Get-VaultValue "auth-client-id" }
if (-not $signinIssuer) { $signinIssuer = (Get-VaultValue "auth-issuer").TrimEnd("/") }
if (-not ($signinClientId -and $signinIssuer)) {
    $auth = az rest --method get --uri "/subscriptions/$subId/resourceGroups/$rg/providers/Microsoft.Web/sites/$app/config/authsettingsV2/list?api-version=2024-04-01" -o json | ConvertFrom-Json
    $aad = $auth.properties.identityProviders.azureActiveDirectory
    if ($aad -and $aad.registration) {
        if (-not $signinClientId) { $signinClientId = [string]$aad.registration.clientId }
        if (-not $signinIssuer) { $signinIssuer = [string]$aad.registration.openIdIssuer }
    }
}
if (-not $UseClientSecret -and -not $NewClientSecret) { $secrets.Remove("auth-client-secret") }
# Keep the sign-in values in Key Vault too, so they can be looked up later.
if ($signinClientId) { $secrets["auth-client-id"] = $signinClientId }
if ($signinIssuer) { $secrets["auth-issuer"] = $signinIssuer }
if ($UseClientSecret -and $signinClientId -and $signinIssuer -and -not $secrets["auth-client-secret"]) {
    $existing = az keyvault secret show --vault-name $vault --name auth-client-secret --query name -o tsv 2>$null
    if (-not $existing) {
        $secure = Read-Host "Paste the client secret VALUE of the Tango app registration" -AsSecureString
        $secrets["auth-client-secret"] = [System.Net.NetworkCredential]::new("", $secure).Password
    }
}
if ($signinClientId -and $signinIssuer) {
    Write-Host "Sign-in: client $signinClientId"
    Write-Host "  issuer $signinIssuer"
} else {
    Write-Host "Sign-in is not set up yet: accounts stay OFF this time (the app keeps working as before)." -ForegroundColor Yellow
}

# 3. Deploy.
$me = az ad signed-in-user show --query id -o tsv
$accountsOn = if ($signinClientId -and $signinIssuer) { "true" } else { "false" }
$useSecret = if ($UseClientSecret -or $NewClientSecret) { "true" } else { "false" }
Write-Host "Deploying main.bicep (takes a few minutes)..."
az deployment sub create `
    --name tango-deployment `
    --location $Location `
    --template-file main.bicep `
    --parameters location=$Location `
        accountsEnabled=$accountsOn `
        ownerEmail=$OwnerEmail `
        allowedEmails=$AllowedEmails `
        accountsSignupMode=$signupMode `
        authClientId=$signinClientId `
        authIssuer=$signinIssuer `
        authUseClientSecret=$useSecret `
        adminPrincipalId=$me `
    --output none
$deployOk = ($LASTEXITCODE -eq 0)
if ($deployOk) { Write-Host "Deployed." }
else { Write-Host "Deployment FAILED (see the error above). Saving secrets to Key Vault anyway so nothing is lost..." -ForegroundColor Red }

# 4. Secrets into Key Vault (new permissions can take a minute or two to apply: retry).
foreach ($key in $secrets.Keys) {
    $value = $secrets[$key]
    if (-not $value) { continue }
    $saved = $false
    for ($try = 1; $try -le 12 -and -not $saved; $try++) {
        $tmp = New-TemporaryFile
        try {
            Set-Content -Path $tmp -Value $value -NoNewline
            az keyvault secret set --vault-name $vault --name $key --file $tmp --output none 2>$null
            if ($LASTEXITCODE -eq 0) { $saved = $true }
        } finally {
            Remove-Item $tmp -Force
        }
        if (-not $saved) { Start-Sleep -Seconds 15 }
    }
    if ($saved) { Write-Host "  saved $key in Key Vault" }
    else { Write-Host "  could not save $key yet: run this script again in a few minutes" -ForegroundColor Yellow }
}

if (-not $deployOk) {
    Write-Host "Stopped before restarting the app. Fix the error above, then run this script again (it is safe to re-run)." -ForegroundColor Red
    exit 1
}

# 5. Restart so the app reads the secrets from Key Vault.
az webapp restart -g $rg -n $app --output none
$hostName = az webapp show -g $rg -n $app --query defaultHostName -o tsv
Write-Host ""
Write-Host "Done. Check: https://$hostName/api/health/accounts" -ForegroundColor Green
Write-Host "Then sign in on your phone: https://$hostName/"
