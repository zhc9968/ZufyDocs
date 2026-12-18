# CLI and Python entry points

## Forms

```text
python mdapi2html.py input.md output.html [options]
python mdapi2html.py --site site.json --outdir dist/ [options]
```

`--all` converts a directory, `--outdir` chooses output, `--toc-depth` sets outline depth, `--theme` accepts `light`, `dark`, or `auto`, and `--var KEY=VALUE` supplies placeholders.

Site mode adds `--check`, `--strict` / `--no-strict`, `--clean` / `--no-clean`, and `--shared-runtime` / `--no-shared-runtime`. Explicit flags override `site.json`.

## Exit behavior

Conversion errors return a non-zero status. Site builds validate local links, assets, and HTML fragments after rendering. Strict mode fails on any issue; relaxed mode reports warnings.

## Python

```python
import mdapi2html

mdapi2html.convert_file("guide.md", "guide.html", lang="en")
mdapi2html.convert_all("docs", "out", lang="en")
mdapi2html.build_site("docs-site/site.json", out_dir="_site", check=True)
```

These functions share the same parser, renderer, and site-builder used by the CLI.

