# netlify-engineer knowledge folder

Reference notes taken from the official Netlify documentation (docs.netlify.com, read 2026-11-30).

- `build-configuration.md` - `netlify.toml`: `[build]` command and publish, `[build.environment]`, and how the file overrides UI settings.
- `python-at-build.md` - Python on the build image: versions, how to pin, automatic `pip install` of `requirements.txt`.
- `dependency-cache.md` - what Netlify caches between builds and how to retry without the cache.
- `headers-redirects.md` - `[[headers]]` and `[[redirects]]` in `netlify.toml`, with a cache-control example for JSON data.
- `functions-languages.md` - languages Netlify Functions support (TypeScript, JavaScript, Go; Python is not offered).
- `deploy-from-git.md` - import from GitHub, deploy on every push, deploy logs, free plan limits.
