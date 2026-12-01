# Headers and redirects on Netlify

Notes from the official Netlify docs, read 2026-11-30.

## Two places to write rules

| Rule type | Plain file (in the publish directory) | In `netlify.toml` |
| --- | --- | --- |
| Headers | `_headers` | `[[headers]]` |
| Redirects | `_redirects` | `[[redirects]]` |

PixelPulse keeps both in `netlify.toml`, so all deploy settings are in one file.

## [[headers]]

```toml
[[headers]]
  for = "/*"
  [headers.values]
    X-Frame-Options = "DENY"
```

- "We use TOML's array of tables to specify each individual header rule."
- `for`: "the path or URL where the headers will be added."
- `values`: "a map of values to add to the response headers."
- "Header field names are case insensitive."

Path rules:

- "Wildcards (`*`) can be used at any place inside of a path segment to match any character."
- "Placeholders (`:placeholders`) can only be used at the start of a path segment to match any character except `/`."
- Wildcards and placeholders cannot be in the same path segment.

Multi-value headers: "In a `netlify.toml`, multi-value headers are expressed with multiline strings."

```toml
[[headers]]
  for = "/*"
  [headers.values]
  cache-control = '''
  max-age=0,
  no-cache,
  no-store,
  must-revalidate'''
```

## Limits to know

- "Custom headers apply only to files Netlify serves from our own backing store." They are not applied to proxied content or to function responses.
- Headers in `_headers` or `netlify.toml` "are global for all builds and cannot be scoped for specific branches or deploy contexts."
- Some header names are ignored because Netlify sets them: `Accept-Ranges`, `Age`, `Allow`, `Alt-Svc`, `Connection`, `Content-Encoding`, `Content-Length`, `Content-Range`, `Date`, `Location`, `Server`, `Set-Cookie`, `Trailer`, `Transfer-Encoding`, `Upgrade`.

## Cache-Control for the JSON data (project example)

The JSON files are rebuilt on every deploy and keep the same file names. Visitors must get the new data after a deploy:

```toml
[[headers]]
  for = "/data/*.json"
  [headers.values]
    Cache-Control = "public, max-age=0, must-revalidate"
```

- The `[[headers]]` syntax is from the Netlify docs. The `Cache-Control` value is our choice. It tells the browser to check with the server before reusing its copy.
- For a large file that rarely changes (the NLTK data zip), a longer `max-age` is reasonable, but then the file name must change when the content changes (for example `nltk_data.v2.zip`).
- Unverified: the default `Cache-Control` value Netlify sends for static files. It is not on the pages we read. Check the response headers in the browser Network tab.

## [[redirects]]

```toml
[[redirects]]
  from = "/old-path"
  to = "/new-path"
  status = 301
  force = false
  query = {path = ":path"}
  conditions = {Language = ["en"], Country = ["US"], Role = ["admin"]}
```

| Key | Meaning (quoted) |
| --- | --- |
| `from` | "The case-sensitive path you want to redirect." |
| `to` | "The URL or path you want to redirect to." |
| `status` | "The HTTP status code you want to use in that redirect; `301` by default." |
| `force` | "Whether to override any existing content in the path or not; `false` by default." |
| `query` | "Query string parameters REQUIRED to match the redirect." |
| `conditions` | "Conditions to match the redirect, including country, role, and cookie presence conditions." |
| `headers` | "Additional request headers to send in proxy redirects." |

Status codes:

- `301` (default): permanent redirect.
- `302`: temporary redirect. "Use this status code instead of `307`, which is currently unsupported."
- `404`: for custom not-found pages. The content changes but the URL does not.
- `200`: a rewrite. "Redirects with this status code will change the server response without changing the URL in the browser address bar."

Order: "The redirects engine will process the first matching rule it finds, reading from top to bottom." And: "Rules in the `_redirects` file are always processed first, followed by rules in the Netlify configuration file."

Shadowing: "There are times where a redirect will not happen because a file will match a URL path. In these cases, you can force the redirect to happen with either a `!` appended to your status code (for `_redirects`) or setting the `force` attribute to be true (on `netlify.toml`)."

Splat example in `_redirects` syntax: `/news/*  /blog/:splat`

## Custom 404 page

"If you add a `404.html` page to your site, it will be picked up and displayed automatically for any failed paths." No redirect rule is needed. PixelPulse is a multi-file static site, not a single-page app, so it does not need a catch-all `/* /index.html 200` rule. Add a small `404.html` instead.

## Sources

- https://docs.netlify.com/manage/routing/headers/
- https://docs.netlify.com/manage/routing/redirects/overview/
- https://docs.netlify.com/manage/routing/redirects/redirect-options/
- https://docs.netlify.com/build/configure-builds/file-based-configuration/
