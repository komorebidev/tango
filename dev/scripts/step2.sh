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
