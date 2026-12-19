# Configuration model

`site.json` is UTF-8 JSON. All relative paths start at the directory containing the manifest.

## Top-level sections

`title`, `description`, and `version` provide identity. `build` controls output and validation. `settings` provides browser-side defaults. `markdown` configures Python-Markdown. `components` selects parts of the built-in `docs` preset. `assets`, `styles`, and `scripts` publish resources. `home`, `nav` / `pages`, and `variants` define content and routes.

`ui.layout` controls sidebar default/min/max width, top-bar height, sheet and document max widths, page-outline width, and collapsed rail width. `ui.spacing` controls main-area padding, document top/bottom/inline padding, column gap, and home Hero/section spacing. Values become CSS custom properties and sidebar resizing reads the same layout config. Control row heights, indicators, radii, colors, and motion timings remain fixed UI language rather than layout constants.

`full_source.enabled` defaults to `true`. It combines every page in the current variant in navigation order into `full_source.path` (default `source.md`). The sidebar footer splits its row between the compact version badge, with the number aligned to the right, and a short semi-accent button labeled `Source` by default. `full_source.href` can override the destination. `###source_button: Custom label` in Markdown renders another button to the same target.

## Placeholder variables

Any config string may contain `{{KEY}}`. Values come from `build.variables` and `--var`. Replacement happens before path and source resolution; Markdown is processed with the same values.

## Assets

An asset entry may be a path or an object with `source` and `dest`. Directories copy recursively. Local Markdown resources under a declared source directory are rewritten from the input tree to the output path.

## Site icon

`icon` accepts a local file or URL. Local files are copied to output `assets/`, and every page receives the correct relative `<link rel="icon">` based on its route depth. `--icon PATH` overrides the config. SVG, PNG, and ICO files are supported.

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

