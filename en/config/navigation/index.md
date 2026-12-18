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

