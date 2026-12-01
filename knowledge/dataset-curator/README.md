# dataset-curator knowledge folder

Reference notes for the dataset subagent of PixelPulse (Video Game Review Analyzer).
Its job is to produce the roughly 300-review sample from Amazon Reviews 2023 (Video_Games) and
to document where it came from. Notes were taken from the dataset's project page, its Hugging
Face dataset card and the Python standard library docs on 2026-11-30. Each file ends with the
URLs that were actually opened.

| File | What it covers |
| --- | --- |
| amazon-reviews-2023.md | What the dataset is, review fields, category sizes, raw file download, citation, licence status as stated |
| sampling.md | Reproducible stratified sampling by star rating, length filter, deduplication, dropping user IDs |
| privacy.md | Which fields are personal data and are dropped, what is kept |

Conventions used in these notes:

- "Page says" = read from the URL listed under Sources.
- "Project decision" = a choice made for PixelPulse, not something the dataset authors state.
- "Unverified" = believed true but not confirmed from a page that was opened.
