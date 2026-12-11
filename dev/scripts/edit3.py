exec(open('/tmp/edit2.py').read().split("edit('bicep/flask.bicep'")[0])
edit('bicep/main.bicep',[
("""@description('Object ID of the person deploying, so they may write Key Vault secrets.')""","""@description('Sign in with a client secret (recommended). false = no secret. FUTURE WORK: see ACCOUNTS-SETUP.md.')
param authUseClientSecret bool = false
@description('Object ID of the person deploying, so they may write Key Vault secrets.')"""),
("""    authIssuer: authIssuer""","""    authIssuer: authIssuer
    authUseClientSecret: authUseClientSecret"""),
])
edit('bicep/setup-accounts.ps1',[
("""    [string]$NewClientSecret = ""
)""","""    [string]$NewClientSecret = "",
    # FUTURE WORK: sign-in runs without a client secret for now. Add -UseClientSecret to
    # switch to the recommended code flow (see ACCOUNTS-SETUP.md, "Future work").
    [switch]$UseClientSecret
)"""),
("""if ($signinClientId -and $signinIssuer -and -not $secrets["auth-client-secret"]) {""","""if (-not $UseClientSecret -and -not $NewClientSecret) { $secrets.Remove("auth-client-secret") }
if ($UseClientSecret -and $signinClientId -and $signinIssuer -and -not $secrets["auth-client-secret"]) {"""),
("""        authIssuer=$signinIssuer `""","""        authIssuer=$signinIssuer `
        authUseClientSecret=$(if ($UseClientSecret -or $NewClientSecret) { "true" } else { "false" }) `"""),
("""  -ClientId and -Issuer come from the "Tango" app registration in your External ID
  tenant. The first time, it asks for that app's client secret (typed, not shown).""","""  -ClientId and -Issuer come from the "Tango" app registration in your External ID
  tenant.

  !! FUTURE WORK: sign-in currently uses NO client secret (ID-token / implicit flow).
  !! To move to the recommended flow later, create a secret and run again with
  !! -UseClientSecret (it asks for the value) - see ACCOUNTS-SETUP.md."""),
])
