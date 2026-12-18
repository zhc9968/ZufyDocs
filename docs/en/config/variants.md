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

