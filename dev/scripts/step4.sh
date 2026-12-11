az webapp deploy --resource-group "${{ steps.app.outputs.rg }}" --name "${{ steps.app.outputs.name }}" --src-path app.zip --type zip
