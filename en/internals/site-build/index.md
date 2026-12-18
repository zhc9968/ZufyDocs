# Site build pipeline

## Configuration and variants

`build_site()` loads JSON, merges variables, resolves build defaults, and prepares all variants. Each variant expands recursive navigation, reads Markdown, and creates a source-to-route map.

## Two-pass rendering

The build renders once to collect search items. It then creates content-addressed search metadata and shards for all variants and renders pages again with the final search URL. Shared CSS and localized JavaScript are generated per UI language.

## Routes and assets

Routes are directory-based. Each page computes its root prefix from route depth, so navigation, resources, Markdown downloads, and search URLs remain relative and work at any subpath.

## Search generation

Search items are split by `shard_size`. The browser loads metadata and shards on first input, then scores title, page, group, description, body, and optional prefix matches.

## Browser runtime

The browser runtime owns theme persistence, sidebar collapse and resizing, reading-aid and code-wrap settings, outline highlighting, copy buttons, lazy search, and back-to-top behavior. Motion can disable every transition without rebuilding.

