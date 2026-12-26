# ZufyDocs complete documentation

> A single-file Markdown-to-HTML converter and composable static documentation-site generator.

---

# ZufyDocs

> A single-file Markdown → HTML converter, designed for API documentation and project guides.

> Language: **English** · [简体中文](README.md)

Turn a `.md` file into a set of beautiful, interactive, cross-linked HTML docs: an auto-generated sidebar outline, light/dark theme switching, one-click code copy, **multi-page chapter splitting**, and automatic rewriting of `.md` links to `.html`.

**Online documentation (recommended):** <https://zhc9968.github.io/ZufyDocs/en/>

- API and configuration reference: [English](docs/API.en.md) · [简体中文](docs/API.md) (online: <https://zhc9968.github.io/ZufyDocs/en/api/>)

- Repository: GitHub <https://github.com/zhc9968/ZufyDocs> · Gitee <https://gitee.com/zhc9968/ZufyDocs>
- License: MIT

## Features

- **Auto outline (On this page)**: builds a sidebar table of contents from `h1`–`h3`, **indented by heading level**, **highlights the current section while scrolling and keeps it visible**, and smooth-scrolls on click. Every level is **individually collapsible** and the state is remembered. Collapses automatically on narrow screens.
- **Chapters (multi-page docs)**: a single `###chapter:` directive splits a long document into chapter pages, generating an index page, chapter preview cards, a sidebar chapter list, and **previous/next chapter navigation**.
- **Composable multi-page documentation tooling**: `--site site.json` defines only the data model for pages, routes, and assets. The layout preset, individual components, home content, and HTML templates are all chosen by the caller. The built-in `docs` preset keeps ZufyDocs's blue theme, typography, and code styling; a caller can replace all of it with custom templates and CSS/JS.
- **Theme switch**: toggle light/dark from the top-right; the choice is stored in `localStorage` and honored on the next visit, otherwise it follows the system `prefers-color-scheme`.
- **Cross-file links**: write `[see here](api.md#section)` and it becomes `api.html#section`. With `--all`, convert a whole directory into a cross-linked HTML site.
- **Code highlight + copy**: powered by Pygments; each code block has a "Copy" button that **scales and highlights** on hover and shows "Copied!" after clicking.
- **Reading aid (for AI)**: every page/chapter has a collapsible "Reading aid" box at the top showing the **raw Markdown source of that page**; a **hidden hint for AI agents** is embedded at the top so AI can read that raw content with less noise.
- **Top unified search**: every page shares one search box backed by a generated `<doc>.search.json` index; searches headings and body text across all chapters and links directly to section anchors.
- **Full Markdown entry**: chaptered docs get a "View full Markdown" link on the index page and a copy of the source as `<doc>.md`, so the complete text is directly readable/downloadable.
- **Bilingual UI**: `--lang zh|en` switches all interface strings (Contents, Chapters, On this page, Previous/Next, Copy, etc.).

## Install dependencies

```bash
pip install markdown pygments beautifulsoup4
```

## Quick start

Convert a single file:

```bash
python zufydocs.py input.md output.html
```

The output `output.html` already contains inlined CSS/JS — **no external resources needed**; just double-click it or drop it on a static server.

## Chapters (multi-page docs)

Split a long document with the following directive (one per line; lines inside code blocks are ignored):

```markdown
# My Document

This preamble appears at the top of the index page.

###chapter: First chapter | One-line summary
## Section A
Body...

###chapter: Second chapter | Another summary
## Section B
Body...
```

Running `python zufydocs.py guide.md guide.html` produces:

```text
guide.html       # index page: preamble + chapter preview cards
guide.1.html     # chapter 1
guide.2.html     # chapter 2
...
```

Each chapter page includes a breadcrumb, a header (number/name/summary), the sidebar chapter list, the page outline, and previous/next navigation at the bottom.

## CLI options

| Option | Description |
| --- | --- |
| `input` | Input Markdown file, or a directory (equivalent to `--all`) |
| `output` | Output HTML file |
| `--toc-depth N` | Outline depth, default `3` (h1–h3) |
| `--theme light\|dark\|auto` | Default theme, default `light` |
| `--lang zh\|en` | UI language strings, default `zh` |
| `--all` | Convert every `.md` / `.markdown` under a directory |
| `--outdir DIR` | Output directory for batch mode (keeps relative structure) |
| `--site SITE_JSON` | Build a complete multi-page site from a JSON manifest; works with `--outdir` |

## Batch conversion: build a cross-linked site

```text
docs/
├── README.md        # contains [API docs](api.md)
└── api.md
```

```bash
python zufydocs.py --all docs/ --outdir site/
```

All links to `api.md` are rewritten to `api.html`, and anchored links like `api.md#section` keep their anchor.

## Full documentation-site mode

`--all` is useful for converting a collection of independent pages. `--site` reads caller-supplied pages, routes, assets, and an optional layout; it does not require API documentation to follow one fixed shape:

```bash
python zufydocs.py --site site.json --outdir dist/
```

Example manifest:

```json
{
  "title": "My Product",
  "description": "Product documentation",
  "version": "v1.0",
  "build": {
    "theme": "light",
    "lang": "en",
    "toc_depth": 3,
    "strict": true,
    "clean": true,
    "shared_runtime": true,
    "search": {
      "shard_size": 120,
      "prefix": true,
      "weights": { "title": 10, "page": 4, "group": 2, "text": 1 }
    }
  },
  "settings": {
    "reading_aid": false,
    "code_wrap": false,
    "motion": true
  },
  "markdown": {
    "extensions": ["footnotes", "def_list", "attr_list"]
  },
  "repo_url": "https://github.com/example/project",
  "layout": "docs",
  "components": {
    "sidebar": true,
    "topbar": true,
    "search": true,
    "toc": true,
    "reading_aid": false,
    "page_navigation": true
  },
  "assets": [
    { "source": "images", "dest": "images" }
  ],
  "home": {
    "eyebrow": "DOCS / C++20",
    "title": "First title line\nSecond title line",
    "description": "Home page summary.",
    "primary_label": "Quick start",
    "primary_href": "guide/start/",
    "sample": {
      "title": "hello.cpp",
      "language": "cpp",
      "source": "examples/hello.cpp",
      "note": "Complete example"
    }
  },
  "nav": [
    {
      "title": "Getting started",
      "items": [
        {
          "title": "Quick start",
          "source": "docs/start.md",
          "route": "guide/start/"
        }
      ]
    },
    {
      "title": "API reference",
      "items": [
        {
          "title": "API",
          "source": "docs/api.md",
          "route": "api/",
          "split_chapters": true
        }
      ]
    }
  ]
}
```

Manifest paths are resolved relative to `site.json`. Each page is written to `route/index.html` alongside `index.md` for copy/download actions. With `split_chapters: true`, `###chapter:` directives create an overview and chapter routes; a third directive segment is an optional slug: `###chapter: Title | Summary | custom-slug`, otherwise numeric routes are used. Asset directories are copied as-is and Markdown links are rewritten to output routes. Search data is split into lazy-loaded shards, scored by configured field weights and prefix matches; `search.json` is still available as a merged integration index.

When the documents do not need groups, omit `nav` and provide `"pages": [...]` directly. The generator treats that as a flat page list instead of forcing a taxonomy first.

Navigation nodes support `children` at arbitrary depth. A node with only `children` acts as a section label. Every `build` option can come from the config file; explicit CLI flags override it. `clean` uses `.zufydocs-manifest.json` to remove only files previously generated by ZufyDocs and no longer produced. `strict` / `--check` validates all generated local links, assets, and fragments. `build.shared_runtime` emits content-addressed shared CSS/JS under `assets/zufydocs/`.

Page layout parameters live under `ui.layout` and `ui.spacing`: sidebar width limits, top-bar height, sheet/document max widths, page-outline width and collapsed width, main-area padding, and document/home spacing are caller-configurable. List rows, indicators, corners, colors, control sizes, and motion are part of the built-in ZufyUI language and are intentionally not exposed as layout configuration.

`settings` contains runtime defaults. The reading aid is hidden by default; enabling it in the site settings panel shows it on every page and persists the choice in the browser. The panel also toggles code wrapping and interface motion.

`layout: "docs"` is only an optional preset. `components` independently enables or disables `sidebar`, `topbar`, `search`, `theme`, `settings`, `variant_switcher`, `toc`, `reading_aid`, `page_actions`, `page_navigation`, `footer`, and `back_to_top`. Omitting `home` does not invent a landing page. For arbitrary Markdown on the home route, use `"home": { "source": "docs/home.md" }`.

Multi-language and versioned docs use `variants`. Each variant may override `title`, `home`, `nav` / `pages`, `lang`, and `ui_lang`, and writes under its own `prefix`:

```json
{
  "variants": [
    { "id": "en-v1", "locale": "en", "locale_label": "English", "version": "v1", "version_label": "v1", "prefix": "v1/en/", "lang": "en", "ui_lang": "en" },
    { "id": "zh-v1", "locale": "zh", "locale_label": "简体中文", "version": "v1", "version_label": "v1", "prefix": "v1/zh/", "lang": "zh-CN", "ui_lang": "zh" }
  ]
}
```

Locale and version selectors are generated in the top bar. Search includes every variant, while previous/next links stay within the current variant.

To take full control of the HTML structure, set `layout` to `"custom"` and provide caller-owned page and home templates:

```json
{
  "layout": "custom",
  "templates": {
    "page": "templates/page.html",
    "home": "templates/home.html"
  },
  "styles": ["theme/custom.css"],
  "scripts": ["theme/custom.js"]
}
```

Templates use literal double-brace placeholders. Page templates can use `TITLE`, `PAGE_TITLE`, `DESCRIPTION`, `ROOT`, `ROUTE`, `SIDEBAR`, `TOPBAR`, `CONTENT`, `PREVNEXT`, `TOC`, `RAW_SOURCE`, `FOOTER`, `STYLES`, `SCRIPTS`, plus `EXTRA_STYLES`, `EXTRA_SCRIPTS`, and `SEARCH_SCRIPT`. Home templates receive `HOME_CONTENT`. If a template omits a placeholder, that component is not inserted. `STYLES` and `SCRIPTS` can also be omitted when the caller supplies a complete external design. `styles` and `scripts` are copied to the output directory and linked relative to each page.

## Custom blocks

Besides standard Markdown, a few semantic blocks are supported (wrapped in `###block_*_start` / `###block_*_end`):

- `green` / `orange` / `red`: tip / warning / danger blocks with a colored left bar;
- `list` + `item`: responsive grid of **feature cards**;
- `ul`: a clean unordered list.

Example:

```markdown
###block_green_start
Green tip: a note about something that went well.
###block_green_end
```

## How it works

1. Split the document into a preamble and chapters by the `###chapter:` directive (ignoring occurrences inside code blocks);
2. Within each part: highlight fenced code blocks and replace them with placeholders;
3. Process custom blocks (nestable), converting their contents recursively;
4. Convert the remaining Markdown with Python-Markdown;
5. Use BeautifulSoup to add heading anchors, build the outline tree, and rewrite `.md` links;
6. Apply the built-in HTML template (inlined CSS/JS); in chapter mode, additionally generate the index and chapter pages.

## Project layout

```text
ZufyDocs/
├── zufydocs.py     # main program (single file)
├── README.md         # Chinese README
├── README.en.md      # this file
├── README.html       # generated docs (Chinese)
├── README.en.html    # generated docs (English)
├── docs/             # bilingual API and configuration reference
├── docs-site/        # manifest and sample used by the published docs site
├── tests/            # site-builder and compatibility regression tests
└── LICENSE           # MIT
```

## License

This project is licensed under the **MIT License**; see [LICENSE](LICENSE) for details.

---

# Quick start

`zufydocs.py` converts one Markdown file or builds a complete static site from a JSON manifest.

## Install

```bash
pip install markdown pygments beautifulsoup4
```

Generated HTML is standalone and does not require Python at runtime.

## Convert one file

```bash
python zufydocs.py input.md output.html
```

Relative Markdown links such as `[API](api.md#types)` are rewritten to `api.html#types`.

## Split chapters

```markdown
# Manual

###chapter: Start | Install and first example | start
## Install

###chapter: Configuration | Field reference | configuration
## Fields
```

The third segment is an optional route slug. Without it, chapters use `1`, `2`, and so on.

## Build a site

```json
{
  "title": "My Docs",
  "nav": [
    {
      "title": "Start",
      "items": [
        { "title": "Install", "source": "docs/install.md", "route": "guide/install/" }
      ]
    }
  ]
}
```

```bash
python zufydocs.py --site site.json --outdir dist --check
```

Each route receives `index.html` and a raw Markdown `index.md` copy. The default site preset adds content-hashed runtime assets, sharded search, and a build manifest.

---

# CLI and Python entry points

## Forms

```text
python zufydocs.py input.md output.html [options]
python zufydocs.py --site site.json --outdir dist/ [options]
```

`--all` converts a directory, `--outdir` chooses output, `--toc-depth` sets outline depth, `--theme` accepts `light`, `dark`, or `auto`, and `--var KEY=VALUE` supplies placeholders.

Site mode adds `--check`, `--strict` / `--no-strict`, `--clean` / `--no-clean`, and `--shared-runtime` / `--no-shared-runtime`. Explicit flags override `site.json`.

## Exit behavior

Conversion errors return a non-zero status. Site builds validate local links, assets, and HTML fragments after rendering. Strict mode fails on any issue; relaxed mode reports warnings.

## Python

```python
import zufydocs

ZufyDocs.convert_file("guide.md", "guide.html", lang="en")
ZufyDocs.convert_all("docs", "out", lang="en")
zufydocs.build_site("docs-site/site.json", out_dir="_site", check=True)
```

These functions share the same parser, renderer, and site-builder used by the CLI.

---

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

---

# Build, settings, and search

## Build fields

`out_dir` chooses the config default output. `theme`, `lang`, and `toc_depth` set rendering defaults. `strict` fails on broken local references. `clean` removes stale manifest-owned files. `shared_runtime` publishes content-hashed CSS and JavaScript under `assets/zufydocs/`.

`default_locale` (default `en`) is the fallback when browser languages match no variant. `auto_locale` (default `true`) redirects an implicit default-prefix route to the matching language on first load. A saved choice from the flag menu wins; explicit prefixes such as `/en/` never redirect.

## Search

```json
{
  "build": {
    "search": {
      "shard_size": 100,
      "prefix": true,
      "weights": {
        "title": 10,
        "page": 4,
        "group": 2,
        "description": 2,
        "text": 1,
        "prefix": 4
      }
    }
  }
}
```

Focusing the search field immediately shows “Updating search index”, loads the latest manifest, and compares its version plus shard paths with `localStorage`. A matching cache is used directly; otherwise only missing shards are downloaded and stale-version keys are removed. Completion refreshes the current query automatically, or restores the hint when the field is empty. Ranking separately scores title, page name, group, description, and body, then adds a prefix bonus when enabled.

## Browser settings

```json
{
  "settings": {
    "reading_aid": false,
    "code_wrap": false,
    "motion": true
  }
}
```

The reading aid is hidden by default but its safe DOM node can still be rendered. The top-bar settings panel toggles it, code wrapping, and interface motion. Choices persist in `localStorage`. `components.reading_aid` controls whether the node exists; `components.settings` controls the panel.

## Components

The `docs` preset supports `sidebar`, `topbar`, `search`, `theme`, `settings`, `variant_switcher`, `toc`, `reading_aid`, `page_actions`, `page_navigation`, `footer`, and `back_to_top`. Omitted switches keep their preset defaults.

---

# Pages, navigation, and home

## Navigation tree

Each group has `title`, optional `description`, and `items`. A page item supplies `title`, `description`, `source`, and `route`. The page is written to `route/index.html` with `index.md` beside it.

Items may contain `children` recursively. A node with only `children` becomes a section label and creates no page. External nodes use `href` and may also contain children.

## Chapter splitting

Set `"split_chapters": true` on a page source. The overview uses the base route; each `###chapter:` becomes a child route using its optional slug or a numeric segment. Explicit children are appended after chapter children.

## Flat pages

Replace `nav` with `"pages": [...]` when grouping is unnecessary.

## Home

Hero mode accepts `eyebrow`, `title`, `description`, `primary_href`, `secondary_href`, `sample`, `paths`, and `links`. A route target automatically receives the current variant prefix.

For arbitrary Markdown, use `"home": { "source": "docs/home.md" }`. The Markdown is rendered directly without the Hero wrapper. Omitting `home` creates no root page.

---

# Locales, versions, and templates

## Variant model

Each entry in `variants` supplies an `id`, optional `locale`, `version`, their display labels, a `prefix`, HTML `lang`, and UI `ui_lang`. It may override `title`, `description`, `home`, `nav` / `pages`, and other top-level fields.

The prefix is also the variant home route. The top bar builds a flag-based locale menu and a version selector. Switching language keeps the current version and prefers the corresponding content route. The choice is saved in `localStorage`, so later visits are not overridden by browser language. Links to shared source files use a global source-to-route table.

Search combines every variant. Previous/next navigation stays inside the current variant.

## Custom templates

```json
{
  "layout": "custom",
  "templates": { "page": "templates/page.html", "home": "templates/home.html" },
  "styles": ["theme/site.css"],
  "scripts": ["theme/site.js"]
}
```

Page tokens include `TITLE`, `PAGE_TITLE`, `DESCRIPTION`, `HTML_LANG`, `THEME`, `ROOT`, `ROUTE`, `BODY_CLASSES`, `ICON`, `SIDEBAR`, `TOPBAR`, `BREADCRUMB`, `SETTINGS`, `CONTENT`, `PREVNEXT`, `TOC`, `RAW_SOURCE`, `SETTINGS_DEFAULTS`, `FOOTER`, `STYLES`, `SCRIPTS`, `EXTRA_STYLES`, and `EXTRA_SCRIPTS`. Home templates receive `HOME_CONTENT`.

Omitting a token omits that component. A template may also omit `STYLES` and `SCRIPTS` to use a completely caller-owned front end.

---

# Markdown syntax

## Chapters

```text
###chapter: Title | Summary | route-slug
```

The directive occupies its own line and is ignored inside fenced code. The trailing summary and slug are optional. Slugs contain letters, digits, dots, underscores, and hyphens.

## Fenced code

The converter extracts fenced blocks first, highlights them with Pygments, then restores them into the Markdown result. Each block receives a language label, copy button, and raw text copy. Unknown languages fall back to `text`.

## Semantic blocks

`block_green_start` / `block_green_end` creates a recommendation block. Replace `green` with `orange` for cautions or `red` for pitfalls.

`block_list_start` / `block_list_end` wraps a card grid. `block_item_start` / `block_item_end` creates one card and also works alone. `block_ul_start` / `block_ul_end` extracts compact list items.

Blocks nest and recursively run the full code and Markdown pipeline.

## Headings and anchors

Existing heading IDs are kept. Otherwise the lowercase text becomes the ID; duplicates receive `-2`, `-3`, and so on. Headings deeper than `toc_depth` still render but stay outside the outline.

## Links

Single-file mode rewrites relative `.md` and `.markdown` targets to `.html`. Site mode resolves each target from the source file directory, checks the current and global source maps, then rewrites page or declared asset links relative to the output page.

## Variables and extensions

`{{KEY}}` placeholders are replaced before parsing in both Markdown and config strings. Python-Markdown always enables `tables`; `markdown.extensions` adds modules and `markdown.configs` supplies their options.

## Full-source button

Place this on its own line in any site page:

```markdown
###source_button: Source
```

It renders a semi-accent button targeting the current language variant's `source.md`. The text after the colon is optional; otherwise `full_source.label` is used. This custom Markdown entry and the default sidebar button share one target.

## Image preview

Standard Markdown images in the document body automatically get a lightbox: click an image, or focus it and press Enter/Space. It supports previous/next navigation, `+`/`-`/wheel zoom, `0` reset, drag-to-pan while zoomed, and closing via Esc, backdrop, or the close button. The caption comes from Markdown `alt` text.

An image can opt out with `data-no-preview`, for example `![Caption](image.png){ data-no-preview }` when `attr_list` is enabled.

---

# ZufyDocs reference

The public interface consists of the command line, Python functions, and the `site.json` model. This manual is split into task-oriented pages so the sidebar and each page outline remain useful as the project grows.

## Start here

Read the [quick start](en/guide/quick-start.md) for installation, one-file conversion, chapter splitting, and the first site. The [CLI and Python guide](en/guide/cli.md) explains flags, precedence, exit behavior, and programmatic calls.

## Configuration

The [configuration model](en/config/overview.md) covers top-level fields, placeholders, and assets. [Build, settings, and search](en/config/build.md) documents validation, cleanup, browser preferences, and sharded scoring. [Navigation and home](en/config/navigation.md) covers recursive trees, chapter slugs, and landing pages. [Locales, versions, and templates](en/config/variants.md) documents variants and literal template tokens.

## Markdown and internals

The [Markdown syntax](en/syntax/markdown.md) page documents every directive and rewrite rule. The internal pages explain the [conversion pipeline](en/internals/pipeline.md), [site generation](en/internals/site-build.md), [output and cleanup](en/internals/output.md), and the [Fluent visual and motion system](en/internals/design.md).

---

# Conversion pipeline

## Six stages

1. Read text and apply variables.
2. Split the preamble and chapters.
3. Extract and highlight fenced code.
4. Recursively process semantic blocks.
5. Convert the remaining Markdown.
6. Enhance headings, links, outline, and template.

`parse_chapters()` scans line by line while tracking code fences. Each chapter stores title, summary, slug, and content.

## Code placeholders

Fenced blocks become unique placeholders before Python-Markdown runs. Pygments output and an escaped raw copy are restored after conversion, so code is never reinterpreted as Markdown.

## Recursive semantic blocks

`process_custom_blocks()` handles outer blocks first and recursively runs code extraction plus Markdown inside each block. This allows nested notes and cards containing lists or code.

## Heading enhancement

`enhance_content()` loads the output into BeautifulSoup, assigns unique heading IDs, and uses a level stack to build the directory tree. Site mode then rewrites links against manifest routes before applying its template.

---

# Site build pipeline

## Configuration and variants

`build_site()` loads JSON, merges variables, resolves build defaults, and prepares all variants. Each variant expands recursive navigation, reads Markdown, and creates a source-to-route map.

## Two-pass rendering

The build renders once to collect search items. It then creates content-addressed search metadata and shards for all variants and renders pages again with the final search URL. Shared CSS and localized JavaScript are generated per UI language.

## Routes and assets

Routes are directory-based. Each page computes its root prefix from route depth, so navigation, resources, Markdown downloads, and search URLs remain relative and work at any subpath.

## Search generation

Search items are split by `shard_size`; each shard script carries its own path. Metadata records a version, shard paths, prefix setting, and weights. Focusing search shows an updating state, diffs the manifest version against `localStorage`, downloads only missing shards, and reruns the current query when ready. Scoring covers title, page, group, description, body, and optional prefix matches.

## Browser runtime

The browser runtime owns theme persistence, sidebar collapse and resizing, reading-aid and code-wrap settings, outline highlighting, copy buttons, lazy search, and back-to-top behavior. Motion can disable every transition without rebuilding.

---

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

---

# Visual system and Fluent motion

## Design goals

The built-in `docs` preset keeps ZufyDocs's blue identity and code styling while using Fluent interaction principles: acrylic surfaces, solid state layers, subtle borders, soft elevation, clear focus rings, and short continuous easing.

## Surfaces and color

Light mode uses translucent white surfaces; dark mode uses deep blue-gray acrylic. The top bar and sidebar blur content behind them, while the reading canvas stays more opaque for legibility.

## State layers

Buttons, navigation links, action chips, and cards share flat state tokens instead of decorative gradients:

```css
--fluent-state-hover: #e6e6e6;
--fluent-state-pressed: #d6d6d6;
--fluent-state-selected: #b2d9ff;
--fluent-selected-fg: #000000;
--fluent-indicator: #0078d6;
```

Hover, pressed, and selected states map directly to ZufyUI `Theme::Light()` roles: `ControlHover`, `ControlPressed`, `Selection`, `Text`, and `Accent`. Dark mode uses the matching `Theme::Dark()` roles. List rows are 28px high with 4px button corners, selected text keeps the theme text color, and the indicator is a 3px capsule at 60% row height. The 30px search field uses `SurfaceAlt` and a soft border at rest, then blends smoothly to `Surface` and `Accent`. It has no browser-style outer focus ring. Its bottom state follows the TextBox clipping algorithm: a 2.5px Accent rounded stroke around an inset rectangle, clipped to the last 2.5px, so the full bottom edge and both lower corners become blue.

The list indicator keeps the `ListView` exponential form and uses web-tuned speed `18`: `1 - exp(-dt * 18)`. Navigation keeps its previous position in session storage and the next page chases the target with `requestAnimationFrame`; keyboard search selection shares this function. A non-accent `Button` uses `Control → ControlHover → ControlPressed`, 100ms EaseOutCubic, and no border. The `ComboBox` button and option hover use 80ms Fluent decelerate; popup and chevron use 110ms decelerate, with the popup attached to the button's left and lower edges.

## Easing

```css
--fluent-ease: cubic-bezier(.215, .61, .355, 1);
--fluent-fast: 80ms;
--fluent-normal: 140ms;
```

Color and border transitions use the fast duration. Layout and panel state transitions use the normal duration. Flyouts and the page canvas fade and scale from 99.5% to 100%. Hover states never translate upward.

## Focus and motion settings

Keyboard focus uses a 2px primary-color outline. The browser motion setting sets `data-site-motion="off"` and disables all site transitions, animations, and smooth scrolling. `prefers-reduced-motion` provides an independent system-level reduction.

The page outline uses a narrower 188px column, a 3px active indicator, and a header button that collapses the entire rail to 38px while remembering the choice. Branch folding remains independent. The version badge lives at the bottom of the sidebar instead of competing with breadcrumbs in the top bar.
