set -euo pipefail
apps=$(az resource list \
  --resource-type Microsoft.Web/sites \
  --tag "github-repo=${GITHUB_REPOSITORY}" \
  --query "[].{name:name, rg:resourceGroup, dir:tags.\"github-app-dir\"}" -o json)
count=$(echo "$apps" | jq length)
if [ "$count" -ne 1 ]; then
  echo "::error::Expected exactly 1 web app tagged github-repo=${GITHUB_REPOSITORY}, found $count. Run setup-github-deploy.ps1 for this repo."
  exit 1
fi
name=$(echo "$apps" | jq -r '.[0].name')
rg=$(echo "$apps" | jq -r '.[0].rg')
dir=$(echo "$apps" | jq -r '.[0].dir // empty')
if [ -z "$dir" ]; then
  mapfile -t found < <(find . -path ./.git -prune -o -name app.py -print \
    | xargs -r -n1 dirname | while read -r d; do [ -f "$d/requirements.txt" ] && echo "$d"; done)
  if [ "${#found[@]}" -ne 1 ]; then
    echo "::error::Found ${#found[@]} folders with app.py + requirements.txt (${found[*]:-none}). Tag the web app with github-app-dir=<folder>."
    exit 1
  fi
  dir="${found[0]}"
fi
[ -f "$dir/app.py" ] || { echo "::error::No app.py in '$dir'."; exit 1; }
host=$(az webapp show -g "$rg" -n "$name" --query defaultHostName -o tsv)
echo "Deploying folder '$dir' to $name (resource group $rg)"
{ echo "name=$name"; echo "rg=$rg"; echo "dir=$dir"; echo "host=$host"; } >> "$GITHUB_OUTPUT"
        run: |
zip -r -q "$GITHUB_WORKSPACE/app.zip" . \
  -x ".git/*" ".venv/*" "venv/*" "*/__pycache__/*" "__pycache__/*" "*.pyc" "zip.py"

      - name: Deploy
        run: >
az webapp deploy
--resource-group "${{ steps.app.outputs.rg }}"
--name "${{ steps.app.outputs.name }}"
--src-path app.zip
--type zip

      - name: Check the site responds
        run: |
for i in $(seq 1 12); do
  code=$(curl -s -o /dev/null -w '%{http_code}' "https://${{ steps.app.outputs.host }}/" || true)
  if [ "$code" -ge 200 ] && [ "$code" -lt 400 ]; then echo "Site is up (HTTP $code)"; exit 0; fi
  echo "Waiting for the site (HTTP $code)…"; sleep 15
done
echo "::error::Site did not respond with a success code after deploy."; exit 1
