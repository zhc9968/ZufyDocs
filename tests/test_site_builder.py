import json
import os
import subprocess
import sys
import tempfile
import unittest

from bs4 import BeautifulSoup


SCRIPT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "zufydocs.py"))


class SiteBuilderTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, SCRIPT, *args],
            cwd=os.path.dirname(SCRIPT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    def make_fixture(self, root, route="guide/start/", split=True):
        os.makedirs(os.path.join(root, "pages"), exist_ok=True)
        os.makedirs(os.path.join(root, "assets"), exist_ok=True)
        with open(os.path.join(root, "assets", "sample.json"), "w", encoding="utf-8") as f:
            f.write('{"ok": true}\n')
        with open(os.path.join(root, "assets", "demo.svg"), "w", encoding="utf-8") as f:
            f.write('<svg xmlns="http://www.w3.org/2000/svg" width="2" height="2"></svg>\n')
        with open(os.path.join(root, "pages", "start.md"), "w", encoding="utf-8") as f:
            f.write(
                "# 快速开始\n\n"
                "正文链接：[参考](../pages/api.md)。\n\n"
                "![示例](../assets/demo.svg)\n\n"
                "## 第一步\n\n"
                "内容。\n\n"
                "## 第二步\n\n"
                "更多内容。\n\n"
                "###source_button: Read full source\n"
            )
        with open(os.path.join(root, "pages", "api.md"), "w", encoding="utf-8") as f:
            f.write(
                "# 转换器参考\n\n这是总览。\n\n"
                "###chapter: 清单 | 配置页面\n"
                "## 页面\n\n说明。\n\n"
                "###chapter: 搜索 | 共享索引\n"
                "## 查询\n\n说明。\n"
            )
        config = {
            "title": "Demo Docs",
            "description": "演示站点。",
            "version": "v1.0",
            "theme": "dark",
            "assets": [{"source": "assets", "dest": "assets"}],
            "home": {
                "title": "第一行\n第二行",
                "primary_href": route,
                "sample": {
                    "title": "sample.json",
                    "language": "json",
                    "source": "assets/sample.json",
                    "note": "示例",
                },
            },
            "nav": [
                {
                    "title": "开始",
                    "items": [
                        {
                            "title": "快速开始",
                            "description": "一分钟上手。",
                            "source": "pages/start.md",
                            "route": route,
                        }
                    ],
                },
                {
                    "title": "API",
                    "items": [
                        {
                            "title": "转换器参考",
                            "source": "pages/api.md",
                            "route": "api/",
                            "split_chapters": split,
                        }
                    ],
                },
            ],
        }
        path = os.path.join(root, "site.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False)
        return path

    def test_builds_site_with_split_chapters_and_shared_search(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = self.make_fixture(tmp)
            out = os.path.join(tmp, "dist")
            result = self.run_cli("--site", config, "--outdir", out, "--lang", "zh")
            self.assertEqual(result.returncode, 0, result.stderr)

            expected = [
                ".nojekyll",
                "index.html",
                "search.json",
                "source.md",
                "assets/sample.json",
                "assets/demo.svg",
                "guide/start/index.html",
                "guide/start/index.md",
                "api/index.html",
                "api/1/index.html",
                "api/2/index.html",
            ]
            for relative in expected:
                self.assertTrue(os.path.isfile(os.path.join(out, *relative.split("/"))), relative)
            search_dir = os.path.join(out, "search")
            self.assertTrue(any(name.startswith("meta-") and name.endswith(".js")
                                for name in os.listdir(search_dir)))
            self.assertTrue(any(name.startswith("shard-") and name.endswith(".js")
                                for name in os.listdir(search_dir)))
            meta_name = next(name for name in os.listdir(search_dir)
                             if name.startswith("meta-") and name.endswith(".js"))
            shard_name = next(name for name in os.listdir(search_dir)
                              if name.startswith("shard-") and name.endswith(".js"))
            with open(os.path.join(search_dir, meta_name), encoding="utf-8") as f:
                self.assertIn('"version":"', f.read())
            with open(os.path.join(search_dir, shard_name), encoding="utf-8") as f:
                self.assertIn('"path":"search/shard-', f.read())

            with open(os.path.join(out, "guide", "start", "index.html"), encoding="utf-8") as f:
                html = f.read()
            self.assertNotIn("__SITE_", html)
            self.assertIn('data-theme="dark"', html)
            self.assertIn("../../api/index.html", html)
            self.assertIn("../../assets/demo.svg", html)
            self.assertIn('class="site-toc"', html)
            self.assertIn('class="site-page-nav"', html)
            self.assertIn('data-root="../../"', html)
            self.assertIn('class="site-source-button site-sidebar-source" href="../../source.md"', html)
            self.assertIn('class="site-source-button" href="../../source.md"', html)
            self.assertIn("Read full source", html)
            with open(os.path.join(out, "source.md"), encoding="utf-8") as f:
                full_source = f.read()
            self.assertIn("Demo Docs 完整文档", full_source)
            self.assertIn("# 快速开始", full_source)
            self.assertIn("# 清单", full_source)

            soup = BeautifulSoup(html, "html.parser")
            self.assertEqual(len(soup.find_all("h1")), 1)
            self.assertEqual(soup.find("h1").get_text(" ", strip=True), "快速开始")
            active = soup.select(".site-sidebar a[aria-current='page']")
            self.assertEqual([node.get_text(" ", strip=True) for node in active], ["快速开始"])

            with open(os.path.join(out, "search.json"), encoding="utf-8") as f:
                index = json.load(f)
            routes = {item["route"] for item in index}
            self.assertEqual(routes, {"", "guide/start/", "api/", "api/1/", "api/2/"})
            self.assertTrue(any(item["title"] == "第一步" for item in index))
            self.assertTrue(all("url" not in item for item in index))

            with open(os.path.join(out, "api", "2", "index.html"), encoding="utf-8") as f:
                chapter_html = f.read()
            chapter_soup = BeautifulSoup(chapter_html, "html.parser")
            self.assertEqual(chapter_soup.find("h1").get_text(" ", strip=True), "搜索")
            self.assertIn('../1/index.html', chapter_html)

    def test_can_disable_chapter_splitting(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = self.make_fixture(tmp, split=False)
            out = os.path.join(tmp, "dist")
            result = self.run_cli("--site", config, "--outdir", out)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(os.path.isfile(os.path.join(out, "api", "index.html")))
            self.assertFalse(os.path.exists(os.path.join(out, "api", "1", "index.html")))
            with open(os.path.join(out, "api", "index.html"), encoding="utf-8") as f:
                html = f.read()
            self.assertIn("###chapter:", html)

    def test_rejects_unsafe_output_route(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = self.make_fixture(tmp, route="../outside/")
            out = os.path.join(tmp, "dist")
            result = self.run_cli("--site", config, "--outdir", out)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(os.path.exists(os.path.join(tmp, "outside")))

    def test_omitting_home_does_not_invent_a_homepage(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = self.make_fixture(tmp)
            with open(config_path, encoding="utf-8") as f:
                config = json.load(f)
            config.pop("home")
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False)
            out = os.path.join(tmp, "dist")
            result = self.run_cli("--site", config_path, "--outdir", out)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(os.path.exists(os.path.join(out, "index.html")))
            self.assertTrue(os.path.isfile(os.path.join(out, "guide", "start", "index.html")))
            with open(os.path.join(out, "guide", "start", "index.html"), encoding="utf-8") as f:
                html = f.read()
            soup = BeautifulSoup(html, "html.parser")
            self.assertIsNone(soup.select_one(".site-nav-home"))
            self.assertTrue(any(node.get_text(" ", strip=True) == "Demo Docs"
                                for node in soup.select(".site-breadcrumb > span")))

    def test_components_are_optional(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = self.make_fixture(tmp)
            with open(config_path, encoding="utf-8") as f:
                config = json.load(f)
            config["components"] = {
                "sidebar": False,
                "topbar": False,
                "search": False,
                "theme": False,
                "toc": False,
                "reading_aid": False,
                "page_actions": False,
                "page_navigation": False,
                "footer": False,
                "back_to_top": False,
            }
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False)
            out = os.path.join(tmp, "dist")
            result = self.run_cli("--site", config_path, "--outdir", out)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(os.path.exists(os.path.join(out, "search.json")))
            self.assertFalse(os.path.exists(os.path.join(out, "search-index.js")))
            with open(os.path.join(out, "guide", "start", "index.html"), encoding="utf-8") as f:
                html = f.read()
            self.assertIn("site-no-sidebar", html)
            self.assertIn("site-no-topbar", html)
            self.assertIn("site-no-search", html)
            soup = BeautifulSoup(html, "html.parser")
            self.assertIsNone(soup.select_one(".site-sidebar"))
            self.assertIsNone(soup.select_one(".site-toc"))
            self.assertIsNone(soup.select_one(".reading-aid"))
            self.assertIsNone(soup.select_one(".site-page-nav"))
            self.assertIsNone(soup.select_one("[data-copy-source]"))
            self.assertFalse(any("search-index.js" in (node.get("src") or "") for node in soup.find_all("script")))

    def test_home_can_be_arbitrary_markdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = self.make_fixture(tmp)
            with open(os.path.join(tmp, "pages", "home.md"), "w", encoding="utf-8") as f:
                f.write("# Custom landing\n\nThis is ordinary Markdown, not a fixed hero.\n\n## Notes\n\nChosen by the caller.\n")
            with open(config_path, encoding="utf-8") as f:
                config = json.load(f)
            config["home"] = {"source": "pages/home.md", "description": "Custom"}
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False)
            out = os.path.join(tmp, "dist")
            result = self.run_cli("--site", config_path, "--outdir", out)
            self.assertEqual(result.returncode, 0, result.stderr)
            with open(os.path.join(out, "index.html"), encoding="utf-8") as f:
                html = f.read()
            self.assertIn("This is ordinary Markdown, not a fixed hero.", html)
            soup = BeautifulSoup(html, "html.parser")
            self.assertIsNone(soup.select_one(".site-home-hero"))
            self.assertEqual(soup.find("h1").get_text(" ", strip=True), "Custom landing")

    def test_custom_templates_styles_and_scripts(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = self.make_fixture(tmp)
            os.makedirs(os.path.join(tmp, "theme"), exist_ok=True)
            os.makedirs(os.path.join(tmp, "templates"), exist_ok=True)
            with open(os.path.join(tmp, "theme", "custom.css"), "w", encoding="utf-8") as f:
                f.write(".caller-layout { color: teal; }\n")
            with open(os.path.join(tmp, "theme", "custom.js"), "w", encoding="utf-8") as f:
                f.write("window.callerScriptLoaded = true;\n")
            page_template = (
                "<!DOCTYPE html><html lang=\"{{HTML_LANG}}\"><head>{{STYLES}}</head>"
                "<body class=\"{{BODY_CLASSES}}\"><div class=\"caller-layout\">"
                "<h1>{{PAGE_TITLE}}</h1>{{CONTENT}}{{PREVNEXT}}</div>{{SCRIPTS}}</body></html>"
            )
            home_template = (
                "<!DOCTYPE html><html lang=\"{{HTML_LANG}}\"><head>{{STYLES}}</head>"
                "<body class=\"{{BODY_CLASSES}}\"><div class=\"caller-home\">{{HOME_CONTENT}}</div>{{SCRIPTS}}</body></html>"
            )
            with open(os.path.join(tmp, "templates", "page.html"), "w", encoding="utf-8") as f:
                f.write(page_template)
            with open(os.path.join(tmp, "templates", "home.html"), "w", encoding="utf-8") as f:
                f.write(home_template)
            with open(config_path, encoding="utf-8") as f:
                config = json.load(f)
            config["layout"] = "custom"
            config["templates"] = {"page": "templates/page.html", "home": "templates/home.html"}
            config["styles"] = ["theme/custom.css"]
            config["scripts"] = ["theme/custom.js"]
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False)
            out = os.path.join(tmp, "dist")
            result = self.run_cli("--site", config_path, "--outdir", out)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(os.path.isfile(os.path.join(out, "theme", "custom.css")))
            self.assertTrue(os.path.isfile(os.path.join(out, "theme", "custom.js")))
            with open(os.path.join(out, "guide", "start", "index.html"), encoding="utf-8") as f:
                html = f.read()
            soup = BeautifulSoup(html, "html.parser")
            self.assertIsNotNone(soup.select_one(".caller-layout"))
            self.assertIsNone(soup.select_one(".site-app"))
            self.assertNotIn("{{", html)
            self.assertNotIn("__SITE_", html)
            self.assertTrue(any((node.get("href") or "") == "../../theme/custom.css" for node in soup.find_all("link")))
            self.assertTrue(any((node.get("src") or "") == "../../theme/custom.js" for node in soup.find_all("script")))
            with open(os.path.join(out, "index.html"), encoding="utf-8") as f:
                home_html = f.read()
            home_soup = BeautifulSoup(home_html, "html.parser")
            self.assertIsNotNone(home_soup.select_one(".caller-home"))
            self.assertTrue(any((node.get("href") or "") == "theme/custom.css" for node in home_soup.find_all("link")))

    def test_flat_pages_manifest_does_not_require_groups(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = self.make_fixture(tmp, split=False)
            with open(config_path, encoding="utf-8") as f:
                config = json.load(f)
            flat_pages = []
            for group in config.pop("nav"):
                flat_pages.extend(group["items"])
            config["pages"] = flat_pages
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False)
            out = os.path.join(tmp, "dist")
            result = self.run_cli("--site", config_path, "--outdir", out)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(os.path.isfile(os.path.join(out, "guide", "start", "index.html")))
            self.assertTrue(os.path.isfile(os.path.join(out, "api", "index.html")))

    def test_config_driven_markdown_tree_slugs_runtime_and_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = self.make_fixture(tmp)
            with open(os.path.join(tmp, "pages", "start.md"), "w", encoding="utf-8") as f:
                f.write(
                    "# 快速开始\n\n一段正文[^note]。\n\n术语\n: 定义内容\n\n"
                    "## 第一步 {#custom-id}\n\n内容。\n\n[^note]: 脚注内容。\n"
                )
            with open(os.path.join(tmp, "pages", "deep.md"), "w", encoding="utf-8") as f:
                f.write("# 深层页面\n\n## 深层小节\n\n内容。\n")
            with open(os.path.join(tmp, "pages", "api.md"), "w", encoding="utf-8") as f:
                f.write(
                    "# API\n\n###chapter: 清单 | 描述 | manifest-guide\n## 页面\n\n内容。\n\n"
                    "###chapter: 搜索 | 描述 | search-guide\n## 查询\n\n内容。\n"
                )
            with open(config_path, encoding="utf-8") as f:
                config = json.load(f)
            config["build"] = {
                "theme": "light",
                "toc_depth": 4,
                "strict": True,
                "clean": True,
                "shared_runtime": True,
                "search": {
                    "shard_size": 1,
                    "prefix": True,
                    "weights": {"title": 10, "text": 1, "prefix": 4},
                },
            }
            config["markdown"] = {
                "extensions": ["footnotes", "def_list", "attr_list"],
                "configs": {},
            }
            config["settings"] = {"reading_aid": False, "code_wrap": False, "motion": True}
            config["ui"] = {
                "layout": {"topbarHeight": 60, "tocWidth": 204, "docMainMaxWidth": 860},
                "spacing": {"mainPaddingX": 12, "docPaddingInline": 40, "docColumnGap": 32},
            }
            config["icon"] = "assets/demo.svg"
            config["nav"][0]["items"][0]["children"] = [{
                "title": "进阶",
                "children": [{
                    "title": "深层页面",
                    "source": "pages/deep.md",
                    "route": "guide/deep/",
                }],
            }]
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False)
            out = os.path.join(tmp, "dist")
            result = self.run_cli("--site", config_path, "--outdir", out)
            self.assertEqual(result.returncode, 0, result.stderr)

            with open(os.path.join(out, "guide", "start", "index.html"), encoding="utf-8") as f:
                html = f.read()
            soup = BeautifulSoup(html, "html.parser")
            self.assertIn('data-site-setting="readingAid"', html)
            self.assertIn("id=\"siteUiTokens\"", html)
            self.assertIn("--ui-toc-width:204px", html)
            self.assertIn("--ui-main-padding-x:12px", html)
            self.assertIn("--ui-doc-padding-inline:40px", html)
            self.assertIn("window.ZUFYDOCS_UI=", html)
            self.assertNotIn("site-show-reading-aid", soup.body.get("class", []))
            self.assertIsNotNone(soup.select_one(".footnote"))
            self.assertIsNotNone(soup.select_one("dl"))
            self.assertTrue(soup.select_one("#custom-id"))
            self.assertTrue(any(node.get("rel") == ["icon"] and
                                (node.get("href") or "").endswith("assets/demo.svg")
                                for node in soup.find_all("link")))
            self.assertIsNone(soup.select_one(".site-doc-layout > style"))
            self.assertTrue(any((node.get("href") or "").startswith("../../assets/zufydocs/runtime-")
                                and (node.get("href") or "").endswith(".css") for node in soup.find_all("link")))
            self.assertTrue(os.path.isfile(os.path.join(out, "guide", "deep", "index.html")))
            self.assertTrue(os.path.isfile(os.path.join(out, "api", "manifest-guide", "index.html")))
            self.assertTrue(os.path.isfile(os.path.join(out, "api", "search-guide", "index.html")))
            self.assertFalse(os.path.exists(os.path.join(out, "api", "1", "index.html")))
            shards = [name for name in os.listdir(os.path.join(out, "search"))
                      if name.startswith("shard-") and name.endswith(".js")]
            self.assertGreater(len(shards), 1)
            self.assertTrue(os.path.isfile(os.path.join(out, ".zufydocs-manifest.json")))
            runtime_dir = os.path.join(out, "assets", "zufydocs")
            runtime_css = next(name for name in os.listdir(runtime_dir) if name.endswith(".css"))
            runtime_js = next(name for name in os.listdir(runtime_dir) if name.endswith(".js"))
            with open(os.path.join(runtime_dir, runtime_css), encoding="utf-8") as f:
                self.assertIn(".site-image-lightbox", f.read())
            with open(os.path.join(runtime_dir, runtime_js), encoding="utf-8") as f:
                self.assertIn("site-image-lightbox", f.read())

    def test_cleanup_uses_manifest_and_strict_link_check_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = self.make_fixture(tmp)
            out = os.path.join(tmp, "dist")
            result = self.run_cli("--site", config_path, "--outdir", out)
            self.assertEqual(result.returncode, 0, result.stderr)
            unrelated = os.path.join(out, "user-owned.txt")
            with open(unrelated, "w", encoding="utf-8") as f:
                f.write("keep\n")
            with open(config_path, encoding="utf-8") as f:
                config = json.load(f)
            config["nav"] = [config["nav"][0]]
            config["components"] = {"search": False}
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False)
            result = self.run_cli("--site", config_path, "--outdir", out, "--no-shared-runtime")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(os.path.exists(os.path.join(out, "api", "index.html")))
            self.assertFalse(os.path.exists(os.path.join(out, "api", "1", "index.md")))
            self.assertFalse(os.path.exists(os.path.join(out, "search.json")))
            self.assertFalse(os.path.exists(os.path.join(out, "search")))
            self.assertTrue(os.path.isfile(unrelated))

            with open(os.path.join(tmp, "pages", "start.md"), "a", encoding="utf-8") as f:
                f.write("\n[坏链接](missing-page.md)\n")
            relaxed = self.run_cli("--site", config_path, "--outdir", os.path.join(tmp, "relaxed"))
            self.assertEqual(relaxed.returncode, 0, relaxed.stderr)
            strict = self.run_cli("--site", config_path, "--outdir", os.path.join(tmp, "strict"), "--check")
            self.assertNotEqual(strict.returncode, 0)

    def test_locale_and_version_variants_build_together(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = self.make_fixture(tmp, split=False)
            with open(config_path, encoding="utf-8") as f:
                config = json.load(f)
            config["build"] = {
                "lang": "zh",
                "shared_runtime": True,
                "default_locale": "en",
                "auto_locale": True,
            }
            config["home"] = {"title": "Docs", "primary_href": "guide/start/"}
            config["variants"] = [
                {"id": "zh-v1", "label": "中文 v1", "locale": "zh", "locale_label": "简体中文",
                 "version": "v1", "version_label": "v1", "prefix": "v1/zh/", "lang": "zh-CN"},
                {"id": "en-v1", "label": "English v1", "locale": "en", "locale_label": "English",
                 "version": "v1", "version_label": "v1", "prefix": "v1/en/", "lang": "en", "ui_lang": "en"},
                {"id": "zh-v2", "label": "中文 v2", "locale": "zh", "locale_label": "简体中文",
                 "version": "v2", "version_label": "v2", "prefix": "v2/zh/", "lang": "zh-CN"},
            ]
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False)
            out = os.path.join(tmp, "dist")
            result = self.run_cli("--site", config_path, "--outdir", out, "--check")
            self.assertEqual(result.returncode, 0, result.stderr)
            for route in ("v1/zh", "v1/en", "v2/zh"):
                self.assertTrue(os.path.isfile(os.path.join(out, *route.split("/"), "index.html")))
                self.assertTrue(os.path.isfile(os.path.join(out, *route.split("/"), "guide", "start", "index.html")))
            with open(os.path.join(out, "v1", "zh", "index.html"), encoding="utf-8") as f:
                variant_home = f.read()
            self.assertIn('href="guide/start/index.html"', variant_home)
            with open(os.path.join(out, "v1", "zh", "guide", "start", "index.html"), encoding="utf-8") as f:
                html = f.read()
            with open(os.path.join(out, "v1", "en", "guide", "start", "index.html"), encoding="utf-8") as f:
                english_html = f.read()
            self.assertIn("Site settings", english_html)
            self.assertIn('lang="en"', english_html)
            self.assertNotIn("zufydocs-site-locale", english_html)
            soup = BeautifulSoup(html, "html.parser")
            self.assertIsNotNone(soup.select_one("#siteLocalePicker"))
            self.assertEqual(len(soup.select(".site-locale-option")), 2)
            self.assertEqual(len(soup.select(".site-variant-control")), 1)
            self.assertIn("../../../en/guide/start/index.html", html)
            self.assertIn("../../../v2/zh/index.html", html)
            self.assertIsNone(soup.select_one(".site-breadcrumb .site-version"))
            self.assertIsNotNone(soup.select_one(".site-sidebar-version"))
            self.assertIsNotNone(soup.select_one("#siteTocCollapse"))
            self.assertIsNotNone(soup.select_one(".site-search-icon svg"))
            with open(os.path.join(out, "search.json"), encoding="utf-8") as f:
                index = json.load(f)
            routes = {item["route"] for item in index}
            self.assertIn("v1/zh/guide/start/", routes)
            self.assertIn("v2/zh/guide/start/", routes)

    def test_browser_locale_detection_with_flag_menu_and_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = self.make_fixture(tmp, split=False)
            with open(config_path, encoding="utf-8") as f:
                config = json.load(f)
            config["build"] = {
                "lang": "zh",
                "default_locale": "en",
                "auto_locale": True,
                "shared_runtime": True,
            }
            config["home"] = {"title": "Docs", "primary_href": "guide/start/"}
            config["variants"] = [
                {
                    "id": "zh", "locale": "zh", "locale_label": "简体中文",
                    "prefix": "", "lang": "zh-CN", "ui_lang": "zh",
                },
                {
                    "id": "en", "locale": "en", "locale_label": "English",
                    "prefix": "en/", "lang": "en", "ui_lang": "en",
                    "title": "Demo Docs", "home": {"title": "Docs English"},
                },
            ]
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False)
            out = os.path.join(tmp, "dist")
            result = self.run_cli("--site", config_path, "--outdir", out, "--check")
            self.assertEqual(result.returncode, 0, result.stderr)
            with open(os.path.join(out, "index.html"), encoding="utf-8") as f:
                default_html = f.read()
            with open(os.path.join(out, "en", "index.html"), encoding="utf-8") as f:
                english_html = f.read()
            self.assertIn('"fallback":"en"', default_html)
            self.assertIn('"en":"en/index.html"', default_html)
            self.assertIn("zufydocs-site-locale", default_html)
            self.assertNotIn("zufydocs-site-locale", english_html)
            soup = BeautifulSoup(default_html, "html.parser")
            self.assertEqual(len(soup.select(".site-locale-option")), 2)
            self.assertIn("data-locale=\"en\"", default_html)
            self.assertIn("data-href=\"en/index.html\"", default_html)

    def test_legacy_single_file_mode_still_builds(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = os.path.join(tmp, "guide.md")
            output = os.path.join(tmp, "guide.html")
            with open(source, "w", encoding="utf-8") as f:
                f.write("# Legacy\n\n## Section\n\nBody.\n")
            result = self.run_cli(source, output, "--lang", "en")
            self.assertEqual(result.returncode, 0, result.stderr)
            with open(output, encoding="utf-8") as f:
                html = f.read()
            self.assertIn('class="layout"', html)
            self.assertIn('id="docSearch"', html)
            self.assertNotIn('class="site-app"', html)


if __name__ == "__main__":
    unittest.main()
