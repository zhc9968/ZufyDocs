# md2html API and configuration reference

This reference documents the `mdapi2html.py` CLI, Python entry points, and the JSON model used by `--site`.

## Command line

```text
python mdapi2html.py input.md output.html [options]
python mdapi2html.py --site site.json --outdir dist/ [options]
```

### Single-file and batch modes

| Option | Description |
| --- | --- |
| `input` | A Markdown file or a directory |
| `output` | Output HTML file; in site mode it can also be an output directory |
| `--all` | Convert every Markdown file under a directory |
| `--outdir DIR` | Output directory for batch or site mode |
| `--toc-depth N` | Outline depth; defaults to `3` in normal mode |
| `--theme light\|dark\|auto` | Default theme; `light` in normal mode |
| `--lang zh\|en` | UI language; `zh` in normal mode |
| `--var KEY=VALUE` | Replace `{{KEY}}` in Markdown and site config, repeatable |
| `--icon PATH` | Local icon path or URL |

### Site options

| Option | Description |
| --- | --- |
| `--site SITE_JSON` | Build a multi-page static site from JSON |
| `--check` | Validate local links, assets, and fragments strictly |
| `--strict` / `--no-strict` | Override config strict validation |
| `--clean` / `--no-clean` | Override stale generated-file cleanup |
| `--shared-runtime` / `--no-shared-runtime` | Override shared hashed CSS/JS |

Explicit CLI values override the config file. `--check` returns a non-zero exit status on any issue.

## Python entry points

```python
import mdapi2html

mdapi2html.convert_file(
    "guide.md",
    "guide.html",
    toc_depth=3,
    theme="light",
    lang="zh",
    variables={"VERSION": "1.0"},
    icon=None,
)

mdapi2html.build_site(
    "docs-site/site.json",
    out_dir="_site",
    check=True,
    variables={"VERSION": "1.0"},
)
```

`convert_all()` accepts an input directory, output directory, and the same options as single-file conversion. Functions raise on failure; the CLI reports the error and exits non-zero.

## Site configuration

All paths are resolved relative to `site.json`:

```json
{
  "title": "My Docs",
  "description": "Documentation summary",
  "version": "v1.0",
  "layout": "docs",
  "theme": "light",
  "repo_url": "https://github.com/example/project",
  "repo_label": "Repository",
  "icon": "icon.ico",
  "build": {},
  "settings": {},
  "markdown": {},
  "components": {},
  "assets": [],
  "styles": [],
  "scripts": [],
  "templates": {},
  "home": {},
  "nav": [],
  "variants": []
}
```

### `build`

| Field | Default | Description |
| --- | --- | --- |
| `out_dir` | `site/` | Output used when the CLI does not specify one |
| `theme` | `light` | `light`, `dark`, or `auto` |
| `lang` | `zh` | Default UI language |
| `toc_depth` | `3` | Heading depth used by the page outline |
| `strict` | `false` | Fail on broken local references or fragments |
| `clean` | `true` | Remove stale files recorded by the previous build |
| `shared_runtime` | `true` | Emit content-hashed shared CSS/JS |
| `variables` | `{}` | Placeholder values for config and Markdown |
| `search` | `{}` | Shard size, weights, and prefix options |

`build.search`:

```json
{
  "shard_size": 120,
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
```

Shards load on the first search. Results are ranked by field weight, exact matches, and prefix matches.

### `settings`

| Field | Default | Description |
| --- | --- | --- |
| `reading_aid` | `false` | Show the raw Markdown reading aid by default |
| `code_wrap` | `false` | Wrap long code lines by default |
| `motion` | `true` | Enable interface transitions |

These values provide the initial browser state. The top-bar settings panel lets each visitor toggle them; choices persist in `localStorage`. `components.settings` controls the panel, while `components.reading_aid` controls whether the hidden reading-aid node exists.

### `markdown`

```json
{
  "extensions": ["footnotes", "def_list", "attr_list"],
  "configs": {
    "toc": { "permalink": false }
  }
}
```

`extensions` and `configs` are passed to Python-Markdown. `tables` is always enabled. An unavailable extension fails the build.

### `components`

The `docs` preset accepts: `sidebar`, `topbar`, `search`, `theme`, `settings`, `variant_switcher`, `toc`, `reading_aid`, `page_actions`, `page_navigation`, `footer`, and `back_to_top`.

Disabling `search` omits search shards. Disabling `settings` omits the settings panel. Disabling `reading_aid` omits the reading-aid node entirely.

## Pages and navigation

Navigation nodes may nest recursively through `children`:

```json
{
  "title": "Start",
  "items": [
    {
      "title": "Guides",
      "children": [
        {
          "title": "Install",
          "source": "docs/install.md",
          "route": "guide/install/"
        }
      ]
    }
  ]
}
```

A node containing only `children` is a section label and does not create a page. Page nodes accept `title`, `description`, `source`, `route`, `split_chapters`, `children`, and external `href`. A flat manifest can replace `nav` with `"pages": [...]`.

### Chapter splitting

```markdown
# Documentation

###chapter: Quick start | First steps | quick-start
## Install

###chapter: Configuration | Complete field reference | configuration
## Fields
```

The three directive segments are title, summary, and optional route slug. Without a slug, chapter routes use `1/`, `2/`, and so on. The overview uses the page's base route.

## Home

```json
{
  "eyebrow": "C++ / CLI",
  "title": "First line\nSecond line",
  "description": "Home summary",
  "primary_label": "Quick start",
  "primary_href": "guide/quick-start/",
  "secondary_label": "API",
  "secondary_href": "api/",
  "sample": {
    "title": "hello.py",
    "language": "python",
    "source": "hello.py",
    "note": "Complete example"
  },
  "paths_title": "Start by task",
  "paths": [],
  "links": []
}
```

Links may target site routes or external URLs. Without `paths`, cards are generated from navigation groups. For arbitrary Markdown use `"home": { "source": "docs/home.md" }`. Omitting `home` omits the root home page.

## Locales and versions: `variants`

```json
{
  "variants": [
    {
      "id": "zh-v1",
      "locale": "zh",
      "locale_label": "简体中文",
      "version": "v1",
      "version_label": "v1",
      "prefix": "v1/zh/",
      "lang": "zh-CN",
      "ui_lang": "zh",
      "nav": []
    },
    {
      "id": "en-v1",
      "locale": "en",
      "locale_label": "English",
      "version": "v1",
      "version_label": "v1",
      "prefix": "v1/en/",
      "lang": "en",
      "ui_lang": "en",
      "nav": []
    }
  ]
}
```

A variant may override `title`, `description`, `home`, `nav` / `pages`, `theme`, and other top-level fields. `prefix` is also the variant's home route. Locale and version selectors appear in the top bar. Search merges all variants; previous/next links stay within the current variant.

## Templates and front-end assets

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

Custom templates use literal `{{TOKEN}}` placeholders:

- Shared: `TITLE`, `DESCRIPTION`, `HTML_LANG`, `THEME`, `ROOT`, `ROUTE`, `BODY_CLASSES`, `ICON`, `STYLES`, `SCRIPTS`, `EXTRA_STYLES`, `EXTRA_SCRIPTS`
- Page: `PAGE_TITLE`, `SIDEBAR`, `TOPBAR`, `BREADCRUMB`, `SETTINGS`, `CONTENT`, `PAGE_BODY`, `PREVNEXT`, `TOC`, `RAW_SOURCE`, `FOOTER`
- Home: `HOME_CONTENT`

Omitting a placeholder omits that component from the output. `STYLES` and `SCRIPTS` may also be omitted for a completely caller-owned design. The `docs` preset uses shared runtime assets; `--no-shared-runtime` restores per-page inline assets.

## Markdown extensions

The converter adds semantic blocks:

- `###block_green_start` / `###block_green_end`: recommendations and success notes
- `###block_orange_start` / `###block_orange_end`: cautions
- `###block_red_start` / `###block_red_end`: pitfalls and danger notes
- `###block_list_start` / `###block_list_end`: feature-card grid
- `###block_item_start` / `###block_item_end`: one feature card
- `###block_ul_start` / `###block_ul_end`: compact list

Blocks nest and preserve highlighted, copyable fenced code.

## Output and validation

Site output contains:

- `index.html` and raw Markdown `index.md` for every route
- `.md2html-manifest.json` with the generated relative file set
- `.nojekyll`
- `assets/md2html/runtime-<hash>.css|js` when shared runtime is enabled
- `search/meta-<hash>.js`, `shard-*.js`, and merged `search.json`
- declared static assets, custom CSS/JS, and template output

Cleanup removes only files recorded by the previous generator manifest; caller-owned files in the output directory are preserved. Strict validation checks generated `href` and `src` targets, local file existence, and HTML fragment IDs.

