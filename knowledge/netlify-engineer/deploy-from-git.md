# Deploying from Git

Notes from the official Netlify docs, read 2026-11-30.

## How continuous deployment works

Quoted from "Create deploys":

- "Continuous deployment works by connecting a repository to a site and keeping the two in sync. This is done using the Git provider's OAuth2 authentication or the Netlify GitHub App."
- "After you set up Git provider permissions and link a repository, Netlify will run your build command and deploy the result whenever you push to your Git repo."

Supported providers: GitHub, GitLab, Bitbucket, Azure DevOps, and Cursor Origin.

## Import a GitHub repository (steps from the quickstart)

1. Sign up for a Netlify account.
2. "Go to your Netlify team account dashboard, choose **Add new project**, then **Import a Git repository**."
3. Choose your Git provider (GitHub).
4. "Follow the authorization prompts to allow Netlify access to your repository."
5. "Specify your publish settings. You can use the default build settings, which auto-detect your project's framework."
6. "Confirm with **Publish**."

PixelPulse has no framework to detect. Its build settings come from `netlify.toml`, which overrides the UI (see `build-configuration.md`). Commit `netlify.toml` before importing, then check that the build command and publish directory shown in the UI match the file.

## Deploy on push to main

- A production deploy "is typically triggered by a Git push to" the production branch. For this project the production branch is `main`.
- Every push to `main` runs the full build: install Python packages, run the NLP pipeline, publish the static files and JSON.
- Pull requests get a Deploy Preview, and other branches can get branch deploys. Both are separate from production.
- The Git workflows page describes an "Enforce Git-based deployments" setting: "you can require that all production deploys are triggered by a Git push to your repository's production branch."

Other ways to deploy exist (drag and drop on Netlify Drop, or `netlify deploy --prod` with the CLI). They skip the Netlify build, so the Python step would not run there. Use Git for PixelPulse.

## Deploy logs

- The deploy log is "A record of everything that happened during a build and deploy, including any errors."
- Open the project in the Netlify UI, go to **Deploys**, and select a deploy to read its log.
- "You can also find all of the software versions your build uses in your site's deploy logs."

What to check in the first log:

1. The Python version line matches `PYTHON_VERSION`.
2. The `pip install` step lists `nltk`, `spacy`, and the model wheel.
3. The build command output shows the review count and the JSON files written.
4. The deploy finishes as published, not failed.

If a build fails, retry it once without the cache before changing code (see `dependency-cache.md`).

## Free plan limits

Netlify has two billing systems. Check which one the account is on.

Credit-based plans (current), from "How credits work":

| Item | Value |
| --- | --- |
| Free plan allowance | 300 credits per month |
| Production deploy | 15 credits each |
| Deploy previews and branch deploys | 0 credits |
| Build minutes | "Build minutes no longer calculated" |
| Bandwidth | 20 credits per GB |
| Web requests | 2 credits per 10,000 requests |
| Compute | 10 credits per GB-hour |
| When credits run out on Free | Hard limit: all projects are paused and visitors see a "Site not available" page |

At 15 credits per production deploy, 300 credits is at most 20 production deploys in a month, and fewer once bandwidth and requests are counted. Do not push to `main` for every small edit. Test locally, batch changes, and use a pull request (Deploy Preview, 0 credits) to check a build.

Legacy plans, from "Legacy pricing plans": Free and Starter get "300 minutes/month" of build minutes, and on Free that is a hard limit. On a legacy account the thing to watch is build time, so keep the Python pipeline fast and let the dependency cache work.

## Checklist before the first deploy

1. Repo is on GitHub, default branch `main`.
2. `netlify.toml` and `requirements.txt` are at the repo root.
3. The build runs locally from a fresh virtual environment with one command.
4. Generated JSON is not committed if the build creates it (or is committed on purpose, but not both).
5. After the deploy, open the live URL and run the QA smoke test.

## Sources

- https://docs.netlify.com/start/quickstarts/deploy-from-repository/
- https://docs.netlify.com/deploy/create-deploys/
- https://docs.netlify.com/build/configure-builds/overview/
- https://docs.netlify.com/build/configure-builds/manage-dependencies/
- https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-credit-based-plans/how-credits-work/
- https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-legacy-plans/legacy-pricing-plans/ (search result excerpt only)
- https://docs.netlify.com/deploy/deploy-types/production-deploy/ (search result excerpt only)
- https://docs.netlify.com/build/git-workflows/overview/ (search result excerpt only)
