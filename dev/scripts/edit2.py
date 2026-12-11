import io
def edit(p, pairs, crlf=None):
    raw=open(p,newline='').read(); is_crlf='\r\n' in raw; s=raw.replace('\r\n','\n')
    for a,b in pairs:
        assert s.count(a)==1,(p,a[:70]); s=s.replace(a,b)
    open(p,'w',newline='').write(s.replace('\n','\r\n') if is_crlf else s)
edit('bicep/flask.bicep',[
("""@description('OpenID issuer of the External ID user flow, e.g. https://<subdomain>.ciamlogin.com/<tenant-id>/v2.0')
param authIssuer string = ''""","""@description('OpenID issuer of the External ID user flow, e.g. https://<subdomain>.ciamlogin.com/<tenant-id>/v2.0')
param authIssuer string = ''
// ⚠️ FUTURE WORK: sign-in currently runs WITHOUT a client secret (implicit / ID-token flow).
// Set this to true (and store the secret in Key Vault as auth-client-secret) to switch to
// the recommended code flow. See bicep/ACCOUNTS-SETUP.md → "Future work: client secret".
@description('Use a client secret for sign-in (recommended code flow). false = no secret, ID-token flow.')
param authUseClientSecret bool = false"""),
("""        {
          name: 'MICROSOFT_PROVIDER_AUTHENTICATION_SECRET'
          value: '${kv}auth-client-secret)'
        }
""",""),
("""      ]
    }
  }
}
resource webAppAuth""","""      ], authUseClientSecret ? [
        {
          name: 'MICROSOFT_PROVIDER_AUTHENTICATION_SECRET'
          value: '${kv}auth-client-secret)'
        }
      ] : [])
    }
  }
}
resource webAppAuth"""),
("""        registration: {
          openIdIssuer: authIssuer
          clientId: authClientId
          clientSecretSettingName: 'MICROSOFT_PROVIDER_AUTHENTICATION_SECRET'
        }""","""        // ⚠️ FUTURE WORK: no clientSecretSettingName = no secret, ID-token (implicit) sign-in.
        registration: authUseClientSecret ? {
          openIdIssuer: authIssuer
          clientId: authClientId
          clientSecretSettingName: 'MICROSOFT_PROVIDER_AUTHENTICATION_SECRET'
        } : {
          openIdIssuer: authIssuer
          clientId: authClientId
        }"""),
])
edit('bicep/flask.bicep',[("""      appSettings: [""","""      appSettings: concat([""")])
