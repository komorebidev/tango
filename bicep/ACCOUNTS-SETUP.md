# Turning on Tango accounts

The code is already deployed and stays **off** until step 3 finishes. Until then Tango works exactly as before.

You need: about 30 minutes, the Azure portal, and Azure Cloud Shell (PowerShell).

## 1. Create the External ID tenant and email-code sign-in (Microsoft Entra admin center)

1. Go to <https://entra.microsoft.com> → **Entra ID** → **Overview** → **Manage tenants** → **Create** → **External** → **Continue**.
   Name it (for example *Tango Users*), choose a domain name (for example `tangousers`), location **Japan** (or nearest), and link your Azure subscription. Creating it takes a few minutes. It is free for up to 50,000 users a month.
2. Switch into the new tenant (gear icon → **Directories + subscriptions** → **Switch**).
3. **Entra ID** → **External Identities** → **All identity providers** → check **Email one-time passcode** is **Configured / Yes**.
4. **Entra ID** → **App registrations** → **New registration**
   - Name: `Tango`
   - Supported account types: **Accounts in this organizational directory only**
   - Redirect URI: **Web** → `https://tangoapp-<suffix>.azurewebsites.net/.auth/login/aad/callback`
     (your app's address + `/.auth/login/aad/callback`)
   - **Register**. Copy the **Application (client) ID**.
5. In that app registration:
   - **Authentication** → under *Implicit grant and hybrid flows* tick **ID tokens** → **Save**.
   - **Certificates & secrets** → **New client secret** → expiry **24 months** → **Add**. Copy the **Value** now (it is shown only once). Put a reminder in your calendar to renew it before it expires.
   - **Token configuration** → **Add optional claim** → **ID** → tick **email** → **Add** (tick the Graph permission box if asked). Tango needs the email to check the allowed list.
   - **Overview** → **Endpoints** → copy **OpenID Connect metadata document**, and delete `/.well-known/openid-configuration` from the end. That is the **Issuer URL**. It looks like `https://tangousers.ciamlogin.com/<tenant-id>/v2.0`.
6. **Entra ID** → **External Identities** → **User flows** → **New user flow**
   - Name: `signin-email`
   - Identity providers: **Email one-time passcode** only
   - User attributes: **Email Address**
   - **Create**, then open the flow → **Applications** → **Add application** → **Tango** → **Select**.
7. Optional: **Company branding** → add the Tango icon and pink background colour so the sign-in page looks like Tango.

## 2. Get the repo into Cloud Shell

Open <https://portal.azure.com> (your normal directory, not the External ID one) → Cloud Shell → **PowerShell**.

```powershell
gh auth login          # once; or use git with a personal access token
gh repo clone komorebidev/tango
cd tango/bicep
```

If it is already cloned: `cd tango; git pull; cd bicep`.

## 3. Run the setup script

```powershell
./setup-accounts.ps1 `
    -OwnerEmail "you@example.com" `
    -AllowedEmails "family1@example.com,family2@example.com" `
    -ClientId "<Application (client) ID>" `
    -Issuer "<Issuer URL>"
```

It asks for the client secret value (paste it; it is not shown). Then it, in order:

1. Reads the current secrets from the web app (GitHub token, Cloudflare ID and token).
2. Deploys the Bicep: Cosmos DB for Table (serverless, free 7-day backup), Key Vault, sign-in settings, Blob soft delete.
3. Writes the secrets into Key Vault. The app settings now point at Key Vault, so redeploying the Bicep never blanks them again.
4. Restarts the app.

Notes:
- The Bicep sets the App Service plan to **B1**. If you had switched to the free tier, switch back afterwards (see `README.md` in this folder).
- To change who is allowed later, run the script again with a new `-AllowedEmails` (same `-ClientId` and `-Issuer`).
- After renewing the client secret, run it again with `-NewClientSecret "<value>"`.

## 4. Check it

1. Open `https://tangoapp-<suffix>.azurewebsites.net/api/health/accounts`. You want `"accounts": true`, `"sign_in": true`, `"storage_ok": true`.
   If `storage_ok` is false, wait 5 minutes (new permissions take time) and reload.
2. Open Tango on your iPhone Home Screen app → **メールでログイン** → enter your email → enter the 6-digit code from Mail.
3. The first time **you** (the owner) sign in, your four decks are copied from GitHub into your account, and this device's streaks and history are moved into your account.
4. If you see 招待されていません, open `/api/health/whoami` while signed in: it shows the email Tango received. If it's empty, check the **email** optional claim in step 1.5.
5. Sign in on the iPad and in Safari too. Their history is merged in.

## 5. Optional: close sign-up

The allowed-emails list already keeps strangers out (they see 招待されていません). To also stop new accounts being created at all once your family has signed in, turn off sign-up on the `signin-email` user flow with Microsoft Graph (`isSignUpAllowed: false`): see "Disable sign-up in a sign-up and sign-in user flow" in the External ID docs.

## Restoring decks (Cosmos DB backup)

Azure portal → **tangocosmos-<suffix>** → **Point In Time Restore** → pick a time in the last 7 days → restore into a new account. Then set the web app setting `COSMOS_TABLE_ENDPOINT` to the new account's Table endpoint and give the app's identity the *Cosmos DB Built-in Data Contributor* role on it (same as `cosmos.bicep`).
