# Turning on Tango accounts

> [!WARNING]
> ## ⚠️ FUTURE WORK: sign-in has NO client secret
>
> **For now, Tango's sign-in deliberately runs without a client secret** (App Service's "implicit" / ID-token flow), so nothing expires and there is nothing to renew.
>
> **This is not Microsoft's recommended setup.** The recommended one is the *authorization code flow with a client secret*: the proof of who you are goes straight from Microsoft to the server instead of passing through the browser.
>
> **To do in the future** (about 10 minutes, see [Future work: client secret](#future-work-client-secret) at the end):
> 1. Create a client secret on the `Tango` app registration (a 10-year one with `az ad app credential reset --years 10`, or 24 months in the portal).
> 2. Run `./setup-accounts.ps1 ... -UseClientSecret` and paste the value.
> 3. Put the expiry date in your calendar.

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
   - **Certificates & secrets**: skip for now (no client secret, see the ⚠️ FUTURE WORK note at the top).
   - **Token configuration** → **Add optional claim** → **ID** → tick **email** and **given_name** → **Add** (tick the Graph permission box if asked). Tango needs the email to check the allowed list, and shows the first name on the splash (おかえり、〇〇さん).
   - **Overview** → **Endpoints** → copy **OpenID Connect metadata document**, and delete `/.well-known/openid-configuration` from the end. That is the **Issuer URL**. It looks like `https://tangousers.ciamlogin.com/<tenant-id>/v2.0`.
6. **Entra ID** → **External Identities** → **User flows** → **New user flow**
   - Name: `signin-email`
   - Identity providers: **Email one-time passcode** only
   - User attributes: **Email Address** and **Given Name** (sign-up asks for the first name once)
   - **Create**, then open the flow → **Applications** → **Add application** → **Tango** → **Select**.
7. **First names live here, not in Tango.** People who signed up before you ticked Given Name have none: **Entra ID** → **Users** → pick the person → **Edit properties** → **First name** → **Save**. They see it after their next sign-in. No name = the normal splash.
8. Optional: **Company branding** → add the Tango icon and pink background colour so the sign-in page looks like Tango.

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

Then it, in order:

1. Reads the current secrets from the web app (GitHub token, Cloudflare ID and token).
2. Deploys the Bicep: Cosmos DB for Table (serverless, free 7-day backup), Key Vault, sign-in settings, Blob soft delete.
3. Writes the secrets into Key Vault. The app settings now point at Key Vault, so redeploying the Bicep never blanks them again.
4. Restarts the app.

Notes:
- The Bicep sets the App Service plan to **B1**. If you had switched to the free tier, switch back afterwards (see `README.md` in this folder).
- To change who is allowed later, run the script again with a new `-AllowedEmails` (same `-ClientId` and `-Issuer`).
- ⚠️ No client secret is used yet: see FUTURE WORK at the top and the last section.

## 4. Check it

1. Open `https://tangoapp-<suffix>.azurewebsites.net/api/health/accounts`. You want `"accounts": true`, `"sign_in": true`, `"storage_ok": true`.
   If `storage_ok` is false, wait 5 minutes (new permissions take time) and reload.
2. Open Tango on your iPhone Home Screen app → **メールでログイン** → enter your email → enter the 6-digit code from Mail.
3. The first time **you** (the owner) sign in, your four decks are copied from GitHub into your account, and this device's streaks and history are moved into your account.
4. If you see 招待されていません, open `/api/health/whoami` while signed in: it shows the email Tango received. If it's empty, check the **email** optional claim in step 1.5. `given_name` there is the name on the splash; if it's empty, check the **given_name** claim and the person's First name (step 1.7).
5. Sign in on the iPad and in Safari too. Their history is merged in.

## 5. Optional: close sign-up

The allowed-emails list already keeps strangers out (they see 招待されていません). To also stop new accounts being created at all once your family has signed in, turn off sign-up on the `signin-email` user flow with Microsoft Graph (`isSignUpAllowed: false`): see "Disable sign-up in a sign-up and sign-in user flow" in the External ID docs.

## Restoring decks (Cosmos DB backup)

Azure portal → **tangocosmos-<suffix>** → **Point In Time Restore** → pick a time in the last 7 days → restore into a new account. Then set the web app setting `COSMOS_TABLE_ENDPOINT` to the new account's Table endpoint and give the app's identity the *Cosmos DB Built-in Data Contributor* role on it (same as `cosmos.bicep`).

## Future work: client secret

> [!IMPORTANT]
> **⚠️ Still to do.** Sign-in currently uses no client secret (ID-token / implicit flow). It works, and nothing expires, but it is weaker than Microsoft's recommended code flow.

**Why it matters:** with a secret, App Service swaps a one-time code for your identity directly with Microsoft, server to server. Without one, the signed ID token comes back through the browser. Tango only needs to know who you are (no access to Outlook, OneDrive, etc.), so the risk is small, but the code flow is the standard.

**How to switch (about 10 minutes):**

1. Create a secret on the `Tango` app registration in the External ID tenant. Either:
   - 10 years, from Cloud Shell (works unless a tenant policy blocks it):
     ```powershell
     az login --tenant <External ID tenant ID> --allow-no-subscriptions
     az ad app credential reset --id <client ID> --years 10 --append --query password -o tsv
     ```
   - or 24 months in the portal: **Certificates & secrets** → **New client secret**.
2. Back in your normal directory, from `tango/bicep`:
   ```powershell
   ./setup-accounts.ps1 -OwnerEmail "..." -AllowedEmails "..." -ClientId "..." -Issuer "..." -UseClientSecret
   ```
   Paste the secret when asked. It goes into Key Vault as `auth-client-secret`, and the sign-in settings switch to the code flow.
3. Put the secret's expiry date in your calendar. When it expires, new sign-ins stop working: create a new one and run step 2 again with `-NewClientSecret "<value>"`.

Nothing else in the app changes.
