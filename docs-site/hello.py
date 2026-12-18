import mdapi2html

mdapi2html.build_site(
    "docs-site/site.json",
    out_dir="_site",
    check=True,
)
