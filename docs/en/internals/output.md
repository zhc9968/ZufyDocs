# Output, validation, and cleanup

## Generated files

Every route writes `index.html` and raw `index.md`. Site roots also contain `.nojekyll`, `.zufydocs-manifest.json`, `search.json`, content-hashed runtime assets, and search shards.

## Tracking

All writes and asset copies register their absolute paths in a build-local tracker. At the end, the tracker becomes the sorted relative file list in `.zufydocs-manifest.json`.

## Cleanup

Cleanup computes the old manifest set minus the current set. Only that difference is deleted, followed by empty parent directories. Caller-owned files that never appeared in the manifest are preserved.

## Reference validation

Validation parses every generated HTML file, resolves `href` and `src` targets, checks directories and files, and rejects paths outside the output root. For HTML fragments it caches every `id` and named anchor and reports missing targets. Warnings are printed normally; strict mode fails the build.

## Shared runtime

Runtime CSS and localized JavaScript are named with the first ten hex characters of SHA-256. Unchanged content keeps its URL; changed content gets a new cache key.

## Safety boundary

Cleanup paths are restricted to validated relative entries inside the output directory. Routes, variant prefixes, and template destinations reject traversal segments before rendering.

