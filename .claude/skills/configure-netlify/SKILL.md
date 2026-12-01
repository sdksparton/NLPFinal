---
name: configure-netlify
description: "Write netlify.toml so the site builds with no settings in the Netlify UI."
---

# Configure netlify

Write netlify.toml so the site builds with no settings in the Netlify UI.

## Steps
1. `[build]` command and publish folder.
2. `PYTHON_VERSION` under `[build.environment]`.
3. Short cache headers for `/data/*`.

## Check
Netlify shows the build command and publish folder on import without typing them.

## Shared by
`netlify-engineer`, `build-pipeline-engineer`
