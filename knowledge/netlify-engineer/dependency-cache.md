# The Netlify dependency cache

Notes from the official Netlify docs, read 2026-11-30.

## What it is

Quoted from "Manage build dependencies":

"The first build you do can take some time while we install all of your dependencies. After the initial build, we'll cache the dependencies so we don't have to install them every time you push an update. This is intended to make subsequent builds faster."

For PixelPulse this means the first deploy installs NLTK, spaCy, and the spaCy model from scratch, and later deploys reuse them.

## What is cached

The docs do not give a fixed list. They say: "You can check which directories are cached by searching for `$NETLIFY_CACHE_DIR` in the `run-build-functions.sh` file for your site's selected build image."

What the docs do state:

- The cache holds "certain directories created when we install your dependencies".
- Node.js: the version "is dynamically fetched using `nvm` and then cached to speed up subsequent builds."
- Rust: the toolchain is cached, and crates are cached in `~/.cargo/registry`.
- The base directory is where the build system performs caching.

Unverified: the exact folder for pip packages. It is not named on the pages we read. Look in `run-build-functions.sh` or in a deploy log before making a claim about it.

Files that the build script downloads by itself (for example NLTK data fetched with `nltk.download`) are not dependency installs. Do not assume they are cached. Either download them on every build, or commit the small data files to the repo.

## When requirements change

Quoted: "If you change your dependency requirements, the next build will re-run the installation command which may update cached dependencies if needed. It isn't guaranteed a change will take place if the previous dependencies still satisfy the installer, though!"

What this means in practice:

- With a loose line such as `nltk>=3.8`, a cached older version still "satisfies the installer", so Netlify may keep it.
- With an exact pin such as `nltk==3.9.4`, pip must install that version. Pinning makes the cache safe.

## Which cache a deploy loads

Quoted from "Build troubleshooting tips":

- "For a deploy to your project's **production branch**, Netlify loads only the production branch build cache."
- "For a **branch deploy**, Netlify loads a build cache unique to that branch. If no cache entry is found, Netlify loads the production branch build cache as a fallback."
- For a Deploy Preview, "a build cache unique to the corresponding pull/merge request is loaded. If no cache entry is found, Netlify loads the production branch build cache as a fallback."

## Clearing the cache

Quoted: "If a build fails, it's worth retrying with a cleared build cache to check if this works better. You can do this by deploying the latest branch commit with the 'Retry without cache' option."

Steps:

1. Open the project in the Netlify UI and go to **Deploys**.
2. Retry the deploy from the latest branch commit.
3. Choose the option that retries without the cache.

Button labels change over time. The manage-dependencies page calls it "the clear cache option" and the troubleshooting page calls it "Retry without cache". Use whichever the UI shows.

## When to suspect the cache

- The build worked locally in a fresh virtual environment but fails on Netlify.
- The deploy log shows an older package version than `requirements.txt` asks for.
- The Python version was changed and compiled packages now fail to import.

In each case: retry without the cache first, then debug.

## Project rules

1. Pin every package with `==`.
2. Never write build output into a cached folder and then depend on it being there. The build must work on an empty cache.
3. The build script must be idempotent: the same input gives the same JSON, with or without a cache.

## Sources

- https://docs.netlify.com/build/configure-builds/manage-dependencies/
- https://docs.netlify.com/build/configure-builds/troubleshooting-tips/
- https://docs.netlify.com/build/configure-builds/overview/
