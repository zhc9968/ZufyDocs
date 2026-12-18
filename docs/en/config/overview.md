# Configuration model

`site.json` is UTF-8 JSON. All relative paths start at the directory containing the manifest.

## Top-level sections

`title`, `description`, and `version` provide identity. `build` controls output and validation. `settings` provides browser-side defaults. `markdown` configures Python-Markdown. `components` selects parts of the built-in `docs` preset. `assets`, `styles`, and `scripts` publish resources. `home`, `nav` / `pages`, and `variants` define content and routes.

## Placeholder variables

Any config string may contain `{{KEY}}`. Values come from `build.variables` and `--var`. Replacement happens before path and source resolution; Markdown is processed with the same values.

## Assets

An asset entry may be a path or an object with `source` and `dest`. Directories copy recursively. Local Markdown resources under a declared source directory are rewritten from the input tree to the output path.

## Minimal manifest

```json
{
  "title": "Docs",
  "pages": [
    { "title": "Intro", "source": "intro.md", "route": "intro/" }
  ]
}
```

Without `home`, no root page is invented. Without `variants`, the manifest is one site.

