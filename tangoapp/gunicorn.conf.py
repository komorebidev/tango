# Gunicorn reads this file by itself when it starts in this folder.
# The start command (appCommandLine in bicep/flask.bicep) sets --bind and --timeout;
# everything else lives here, so changing it only needs an app deploy, not a Bicep deploy.

# One worker: AI jobs (hints, explanations, readings, adding words) keep their
# status in this process's memory. A second worker would not see them.
# Each extra worker is also a full copy of the app, and memory on B1 is tight.
workers = 1

# Threads let that one worker answer several requests at once, so a slow
# AI call or database save doesn't hold up page loads, scripts and syncs.
# Each thread adds only a few MB.
threads = 4
