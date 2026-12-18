# Quick start

`mdapi2html.py` converts one Markdown file or builds a complete static site from a JSON manifest.

## Install

```bash
pip install markdown pygments beautifulsoup4
```

Generated HTML is standalone and does not require Python at runtime.

## Convert one file

```bash
python mdapi2html.py input.md output.html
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
python mdapi2html.py --site site.json --outdir dist --check
```

Each route receives `index.html` and a raw Markdown `index.md` copy. The default site preset adds content-hashed runtime assets, sharded search, and a build manifest.

