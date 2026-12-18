# mdapi2html

> A single-file Markdown → HTML converter, designed for API documentation and project guides.

> Language: **English** · [简体中文](README.md)

Turn a `.md` file into a set of beautiful, interactive, cross-linked HTML docs: an auto-generated sidebar outline, light/dark theme switching, one-click code copy, **multi-page chapter splitting**, and automatic rewriting of `.md` links to `.html`.

**Online documentation (recommended):** <https://zhc9968.github.io/md2html/en/>

- API and configuration reference: [English](docs/API.en.md) · [简体中文](docs/API.md) (online: <https://zhc9968.github.io/md2html/en/api/>)

- Repository: GitHub <https://github.com/zhc9968/md2html> · Gitee <https://gitee.com/zhc9968/md2html>
- License: MIT

## Features

- **Auto outline (On this page)**: builds a sidebar table of contents from `h1`–`h3`, **indented by heading level**, **highlights the current section while scrolling and keeps it visible**, and smooth-scrolls on click. Every level is **individually collapsible** and the state is remembered. Collapses automatically on narrow screens.
- **Chapters (multi-page docs)**: a single `###chapter:` directive splits a long document into chapter pages, generating an index page, chapter preview cards, a sidebar chapter list, and **previous/next chapter navigation**.
- **Composable multi-page documentation tooling**: `--site site.json` defines only the data model for pages, routes, and assets. The layout preset, individual components, home content, and HTML templates are all chosen by the caller. The built-in `docs` preset keeps md2html's blue theme, typography, and code styling; a caller can replace all of it with custom templates and CSS/JS.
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
python mdapi2html.py input.md output.html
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

Running `python mdapi2html.py guide.md guide.html` produces:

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
python mdapi2html.py --all docs/ --outdir site/
```

All links to `api.md` are rewritten to `api.html`, and anchored links like `api.md#section` keep their anchor.

## Full documentation-site mode

`--all` is useful for converting a collection of independent pages. `--site` reads caller-supplied pages, routes, assets, and an optional layout; it does not require API documentation to follow one fixed shape:

```bash
python mdapi2html.py --site site.json --outdir dist/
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

Navigation nodes support `children` at arbitrary depth. A node with only `children` acts as a section label. Every `build` option can come from the config file; explicit CLI flags override it. `clean` uses `.md2html-manifest.json` to remove only files previously generated by md2html and no longer produced. `strict` / `--check` validates all generated local links, assets, and fragments. `build.shared_runtime` emits content-addressed shared CSS/JS under `assets/md2html/`.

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
md2html/
├── mdapi2html.py     # main program (single file)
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
