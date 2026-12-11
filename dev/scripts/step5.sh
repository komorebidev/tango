for i in $(seq 1 12); do
  code=$(curl -s -o /dev/null -w '%{http_code}' "https://${{ steps.app.outputs.host }}/" || true)
  if [ "$code" -ge 200 ] && [ "$code" -lt 400 ]; then echo "Site is up (HTTP $code)"; exit 0; fi
  echo "Waiting for the site (HTTP $code)…"; sleep 15
done
echo "::error::Site did not respond with a success code after deploy."; exit 1
