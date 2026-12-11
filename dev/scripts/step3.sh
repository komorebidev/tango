zip -r -q "$GITHUB_WORKSPACE/app.zip" . \
  -x ".git/*" ".venv/*" "venv/*" "*/__pycache__/*" "__pycache__/*" "*.pyc" "zip.py"
