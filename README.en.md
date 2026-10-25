# mdapi2html

> A single-file Markdown → HTML converter, designed for API documentation and project guides.

> Language: **English** · [简体中文](README.md)

Turn a `.md` file into a set of beautiful, interactive, cross-linked HTML docs: an auto-generated sidebar outline, light/dark theme switching, one-click code copy, **multi-page chapter splitting**, and automatic rewriting of `.md` links to `.html`.

**Online documentation (recommended):** <https://zhc9968.github.io/md2html/README.en.html>

- Repository: GitHub <https://github.com/zhc9968/md2html> · Gitee <https://gitee.com/zhc9968/md2html>
- License: GPL-2.0

## Features

- **Auto outline (On this page)**: builds a sidebar table of contents from `h1`–`h3`, **indented by heading level**, **highlights the current section while scrolling and keeps it visible**, and smooth-scrolls on click. Every level is **individually collapsible** and the state is remembered. Collapses automatically on narrow screens.
- **Chapters (multi-page docs)**: a single `###chapter:` directive splits a long document into chapter pages, generating an index page, chapter preview cards, a sidebar chapter list, and **previous/next chapter navigation**.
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
└── LICENSE           # GPL-2.0
```

## License

This project is licensed under **GPL-2.0**; see [LICENSE](LICENSE) for details.
