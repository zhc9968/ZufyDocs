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

