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

