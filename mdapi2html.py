import re
import uuid
import sys
import os
import glob
import argparse
from markdown import Markdown
from pygments import highlight
from pygments.lexers import get_lexer_by_name
from pygments.formatters import HtmlFormatter
from pygments.util import ClassNotFound
from bs4 import BeautifulSoup


# ============================================================
#  基础工具
# ============================================================
def generate_id():
    return "code-" + str(uuid.uuid4())[:8]


def escape_html(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def highlight_code(code, lang):
    try:
        lexer = get_lexer_by_name(lang, stripall=True)
    except ClassNotFound:
        lexer = get_lexer_by_name('text', stripall=True)

    formatter = HtmlFormatter(style='default', cssclass="highlight", linenos=False)
    return highlight(code, lexer, formatter)


def generate_code_html(lang, highlighted_code, raw_code):
    """生成代码块的HTML结构"""
    code_id = generate_id()
    escaped_code = escape_html(raw_code)

    return f'''
<div class="code-container">
    <div class="code-header">
        <span class="code-language">{lang}</span>
        <button class="copy-btn" onmouseenter="animateButton(this)" onclick="copyCode('{code_id}', this)">复制</button>
    </div>
    {highlighted_code}
    <pre id="{code_id}" style="display: none;">{escaped_code}</pre>
</div>
    ''', code_id


# ============================================================
#  自定义区块（green / orange / red / list / ul / item）
# ============================================================
def process_custom_blocks(md_content):
    def process_block(block_type, content):
        content = process_all_blocks(content)
        content, code_blocks = extract_code_blocks(content)

        md = Markdown(extensions=['tables'])
        html_content = md.convert(content)
        html_content = replace_code_blocks(html_content, code_blocks)

        if block_type == "green":
            return f'<div class="green">\n{html_content}\n</div>'
        elif block_type == "orange":
            return f'<div class="orange">\n{html_content}\n</div>'
        elif block_type == "red":
            return f'<div class="red">\n{html_content}\n</div>'
        elif block_type == "list":
            return f'<div class="feature-list">\n{html_content}\n</div>'
        elif block_type == "ul":
            soup = BeautifulSoup(html_content, 'html.parser')
            items = []
            for li in soup.find_all('li'):
                items.append(f'<li>{li.get_text().strip()}</li>')
            return f'<ul>\n{"".join(items)}\n</ul>'
        elif block_type == "item":
            return f'<div class="feature-item" onmouseover="animateFeature(this)" onmouseout="resetFeature(this)">\n{html_content}\n</div>'

    def process_all_blocks(content):
        block_types = {
            "green": r'###block_green_start\n([\s\S]*?)\n###block_green_end',
            "orange": r'###block_orange_start\n([\s\S]*?)\n###block_orange_end',
            "red": r'###block_red_start\n([\s\S]*?)\n###block_red_end',
            "list": r'###block_list_start\n([\s\S]*?)\n###block_list_end',
            "ul": r'###block_ul_start\n([\s\S]*?)\n###block_ul_end',
            "item": r'###block_item_start\n([\s\S]*?)\n###block_item_end'
        }

        for block_type, pattern in block_types.items():
            def replace(match):
                inner_content = match.group(1)
                return process_block(block_type, inner_content)

            content = re.sub(pattern, replace, content)

        return content

    def extract_code_blocks(content):
        code_blocks = []

        def replace_with_placeholder(match):
            lang = match.group(1) or 'text'
            code = match.group(2)
            block_id = f"CODE_BLOCK_{len(code_blocks)}"
            code_blocks.append((lang, code))
            return f"@@@CODE_BLOCK_PLACEHOLDER_{block_id}@@@"

        content = re.sub(r'```(\w*)\n([\s\S]*?)\n```', replace_with_placeholder, content)
        return content, code_blocks

    def replace_code_blocks(content, code_blocks):
        for i, (lang, code) in enumerate(code_blocks):
            placeholder = f"@@@CODE_BLOCK_PLACEHOLDER_CODE_BLOCK_{i}@@@"
            if placeholder in content:
                highlighted_code = highlight_code(code, lang)
                code_html, _ = generate_code_html(lang, highlighted_code, code)
                content = content.replace(placeholder, code_html)
        return content

    return process_all_blocks(md_content)


def process_markdown(md_content):
    def handle_code_block(match):
        lang = match.group(1) or 'text'
        code = match.group(2)
        highlighted_code = highlight_code(code, lang)
        code_html, _ = generate_code_html(lang, highlighted_code, code)
        return code_html

    md_content = re.sub(
        r'```(\w*)\n([\s\S]*?)\n```',
        handle_code_block,
        md_content
    )

    md_content = process_custom_blocks(md_content)

    md = Markdown(extensions=['tables'])
    html_content = md.convert(md_content)

    return html_content


# ============================================================
#  新增：自动大纲（锚点 + 目录树）
# ============================================================
def slugify(text):
    text = text.strip().lower()
    # 保留中日韩、字母、数字、空格、连字符
    text = re.sub(r'[^\w\u4e00-\u9fff\u3040-\u30ff\- ]+', '', text, flags=re.UNICODE)
    text = re.sub(r'\s+', '-', text).strip('-')
    return text or 'section'


def build_toc_nodes(headings):
    root = []
    stack = []
    for lvl, text, slug in headings:
        node = {'level': lvl, 'text': text, 'slug': slug, 'children': []}
        while stack and stack[-1][0] >= lvl:
            stack.pop()
        if stack:
            stack[-1][1].append(node)
        else:
            root.append(node)
        stack.append((lvl, node['children']))
    return root


def render_toc(nodes):
    if not nodes:
        return ''
    items = []
    for n in nodes:
        children = render_toc(n['children'])
        items.append(
            f'<li><a href="#{n["slug"]}" data-target="{n["slug"]}">{escape_html(n["text"])}</a>{children}</li>'
        )
    return '<ul class="toc-list">' + ''.join(items) + '</ul>'


def enhance_content(html_content, toc_depth=3):
    """给标题加锚点 id，并生成大纲 HTML"""
    soup = BeautifulSoup(html_content, 'html.parser')
    used = set()
    headings = []

    for h in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
        lvl = int(h.name[1])
        if lvl > toc_depth:
            continue
        text = h.get_text().strip()
        slug = h.get('id') or slugify(text)
        base = slug
        i = 1
        while slug in used:
            i += 1
            slug = f"{base}-{i}"
        used.add(slug)
        h['id'] = slug
        headings.append((lvl, text, slug))

    toc_html = render_toc(build_toc_nodes(headings))
    return soup, toc_html


def rewrite_links(soup):
    """把文档内的 .md / .markdown 链接改写成 .html，实现跨文件跳转"""
    for a in soup.find_all('a', href=True):
        href = a['href']
        if not href or href.startswith('#') or re.match(r'^[a-zA-Z][a-zA-Z0-9+.\-]*:', href):
            continue
        path, sep, frag = href.partition('#')
        new_path = re.sub(r'\.(md|markdown)$', '.html', path, flags=re.IGNORECASE)
        a['href'] = new_path + (sep + frag if sep else '')


# ============================================================
#  HTML 模板（CSS / JS 用普通字符串，避免 f-string 花括号转义）
# ============================================================
CSS = r'''
:root {
    --primary-color: #3498db;
    --secondary-color: #2980b9;
    --text-color: #333;
    --bg-color: #f9f9f9;
    --code-bg: #f0f0f0;
    --border-color: #ddd;
    --success-color: #2ecc71;
    --warning-color: #f39c12;
    --error-color: #e74c3c;
    --muted-color: #6b7785;
    --hover-shadow: 0 8px 16px rgba(0,0,0,0.1);
    --active-shadow: 0 4px 8px rgba(0,0,0,0.15);
    --toc-active-bg: rgba(52,152,219,0.10);
    --panel-bg: #ffffff;
}
html[data-theme="dark"] {
    --primary-color: #5dade2;
    --secondary-color: #3498db;
    --text-color: #e6e6e6;
    --bg-color: #1b2631;
    --code-bg: #2c3e50;
    --border-color: #4a5a68;
    --muted-color: #9aa7b4;
    --hover-shadow: 0 8px 16px rgba(0,0,0,0.4);
    --active-shadow: 0 4px 8px rgba(0,0,0,0.5);
    --toc-active-bg: rgba(93,173,226,0.15);
    --panel-bg: #22303c;
}
* { box-sizing: border-box; }
body {
    font-family: 'Noto Sans SC', 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    line-height: 1.8;
    color: var(--text-color);
    background-color: var(--bg-color);
    margin: 0;
    padding: 0;
    text-rendering: optimizeLegibility;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
}
.layout {
    display: flex;
    align-items: flex-start;
    gap: 32px;
    max-width: 1400px;
    margin: 0 auto;
    padding: 28px 24px 90px;
}
.content { flex: 1 1 auto; min-width: 0; max-width: 1100px; }

/* ---------- 大纲侧栏 ---------- */
.toc-sidebar {
    position: sticky;
    top: 76px;
    flex: 0 0 250px;
    width: 250px;
    max-height: calc(100vh - 100px);
    overflow-y: auto;
    padding: 4px 4px 4px 0;
    font-size: 0.85rem;
}
.toc-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.75rem;
    letter-spacing: 0.06em;
    color: var(--muted-color);
    margin-bottom: 8px;
    padding-left: 12px;
}
.toc-collapse {
    background: none; border: none; color: var(--muted-color);
    cursor: pointer; font-size: 1rem; line-height: 1; padding: 2px 6px;
    border-radius: 4px; transition: all .2s ease;
}
.toc-collapse:hover { background: var(--toc-active-bg); color: var(--primary-color); }
.toc-list, .toc-sublist { list-style: none; margin: 0; padding: 0; }
.toc-sublist { padding-left: 12px; }
.toc-list a {
    display: block;
    color: var(--muted-color);
    text-decoration: none;
    line-height: 1.5;
    padding: 4px 8px 4px 12px;
    border-left: 2px solid transparent;
    transition: color .2s ease, border-color .2s ease, background .2s ease;
    word-break: break-word;
}
.toc-list a:hover { color: var(--primary-color); }
.toc-list a.active {
    color: var(--primary-color);
    border-left-color: var(--primary-color);
    background: var(--toc-active-bg);
    font-weight: 600;
}
.toc-list .toc-sublist a { font-size: 0.8rem; }

/* ---------- 折叠控制 ---------- */
.toc-toggle {
    position: fixed; top: 14px; left: 14px; z-index: 200;
    display: none; align-items: center; justify-content: center;
    width: 42px; height: 42px; border-radius: 50%;
    border: 1px solid var(--border-color);
    background: var(--panel-bg); color: var(--text-color);
    font-size: 1.15rem; cursor: pointer;
    box-shadow: 0 2px 10px rgba(0,0,0,0.15);
    transition: transform .2s ease;
}
.toc-toggle:hover { transform: scale(1.08); color: var(--primary-color); }
body.toc-collapsed .toc-sidebar { display: none; }
body.toc-collapsed .toc-toggle { display: flex; }
body.no-toc .toc-sidebar { display: none; }
body.no-toc .toc-toggle { display: none; }

/* ---------- 主题切换 ---------- */
.theme-toggle {
    position: fixed; top: 14px; right: 18px; z-index: 200;
    display: flex; align-items: center; justify-content: center;
    width: 42px; height: 42px; border-radius: 50%;
    border: 1px solid var(--border-color);
    background: var(--panel-bg); color: var(--text-color);
    font-size: 1.15rem; cursor: pointer;
    box-shadow: 0 2px 10px rgba(0,0,0,0.15);
    transition: transform .2s ease;
}
.theme-toggle:hover { transform: scale(1.08) rotate(15deg); color: var(--primary-color); }

/* ---------- 正文排版 ---------- */
p { margin: 1.2em 0; text-align: justify; letter-spacing: 0.02em; }
img { max-width: 100%; height: auto; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); transition: all 0.3s ease; margin: 15px 0; display: block; }
img:hover { transform: scale(1.02); box-shadow: 0 6px 12px rgba(0,0,0,0.15); }
.image-container { text-align: center; margin: 20px 0; }
.image-caption { font-style: italic; color: var(--muted-color); margin-top: 8px; font-size: 0.9em; }
.code-header { display: flex; justify-content: space-between; align-items: center; background-color: rgba(0,0,0,0.1); padding: 5px 10px; border-radius: 5px 5px 0 0; font-size: 0.8em; }
.code-language { color: var(--text-color); opacity: 0.8; font-weight: bold; }
.copy-btn { background-color: var(--primary-color); color: white; border: none; padding: 3px 8px; border-radius: 3px; cursor: pointer; font-size: 0.7em; transition: all 0.3s ease; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
.copy-btn:hover { transform: translateY(-2px); box-shadow: var(--hover-shadow); }
.copy-btn:active { transform: translateY(0); box-shadow: var(--active-shadow); }
pre, code, .highlight { font-family: 'Fira Code', 'Consolas', 'Monaco', 'Andale Mono', 'Noto Sans SC', monospace; font-size: 0.95em; line-height: 1.5; }
pre { padding: 15px; overflow-x: auto; border-radius: 0 0 5px 5px; border-left: 4px solid var(--primary-color); tab-size: 4; background-color: var(--code-bg); margin: 0; }
.highlight { background-color: var(--code-bg); border-radius: 0 0 5px 5px; padding: 0; margin: 0; }
.code-container { position: relative; margin: 20px 0; border-radius: 5px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); background-color: var(--code-bg); overflow: hidden; transition: transform 0.3s ease; }
.code-container:hover { transform: translateY(-3px); box-shadow: var(--hover-shadow); }
.back-to-top { position: fixed; bottom: 30px; right: 30px; background-color: var(--primary-color); color: white; width: 50px; height: 50px; border-radius: 50%; display: flex; align-items: center; justify-content: center; cursor: pointer; opacity: 0; visibility: hidden; transition: all 0.3s ease; box-shadow: 0 2px 10px rgba(0,0,0,0.2); z-index: 100; }
.back-to-top.show { opacity: 1; visibility: visible; }
.back-to-top:hover { transform: scale(1.1); }
h1, h2, h3, h4 { color: var(--primary-color); margin-top: 1.5em; transition: all 0.3s ease; scroll-margin-top: 78px; }
h1 { border-bottom: 2px solid var(--primary-color); padding-bottom: 10px; }
code { font-family: 'Consolas', 'Courier New', monospace; background-color: var(--code-bg); padding: 2px 5px; border-radius: 3px; transition: all 0.2s; }
code:hover { background-color: rgba(0,0,0,0.1); }
.green { background-color: #e8f8f5; border-left: 4px solid var(--success-color); padding: 15px; margin: 20px 0; border-radius: 0 5px 5px 0; transition: all 0.3s ease; }
.green:hover { transform: translateX(5px); }
.orange { background-color: #fff8e6; border-left: 4px solid var(--warning-color); padding: 15px; margin: 20px 0; border-radius: 0 5px 5px 0; transition: all 0.3s ease; }
.orange:hover { transform: translateX(5px); }
.red { background-color: #ffebee; border-left: 4px solid var(--error-color); padding: 15px; margin: 20px 0; border-radius: 0 5px 5px 0; transition: all 0.3s ease; }
.red:hover { transform: translateX(5px); }
table { width: 100%; border-collapse: collapse; margin: 15px 0; }
th, td { border: 1px solid var(--border-color); padding: 8px 12px; text-align: left; transition: all 0.2s; }
tr:hover td { background-color: rgba(0,0,0,0.05); }
th { background-color: var(--primary-color); color: white; }
.feature-list { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 15px; margin: 20px 0; }
.feature-item { background-color: rgba(127,127,127,0.08); padding: 15px; border-radius: 5px; box-shadow: 0 2px 5px rgba(0,0,0,0.05); transition: all 0.3s ease; cursor: pointer; border: 1px solid rgba(127,127,127,0.12); }
.feature-item:hover { transform: translateY(-5px) scale(1.02); box-shadow: var(--hover-shadow); z-index: 2; }
ul { padding-left: 20px; }
li { margin: 5px 0; transition: all 0.2s; }
li:hover { transform: translateX(3px); }
pre { line-height: 125%; }
.highlight { background: #f8f8f8; }
.highlight .hll { background-color: #ffffcc }
.highlight .c, .highlight .ch, .highlight .cm, .highlight .cpf, .highlight .c1, .highlight .cs { color: #3D7B7B; font-style: italic }
.highlight .k, .highlight .kc, .highlight .kd, .highlight .kn, .highlight .kr, .highlight .nb, .highlight .bp { color: #008000; font-weight: bold }
.highlight .o, .highlight .ow { color: #666 }
.highlight .s, .highlight .sa, .highlight .sb, .highlight .sc, .highlight .dl, .highlight .sd, .highlight .s2, .highlight .sh, .highlight .sx, .highlight .s1, .highlight .sr { color: #BA2121 }
.highlight .m, .highlight .mb, .highlight .mf, .highlight .mh, .highlight .mi, .highlight .mo, .highlight .il { color: #666 }
.highlight .nc, .highlight .nn, .highlight .nf, .highlight .fm { color: #0000FF }
.highlight .nv, .highlight .vc, .highlight .vg, .highlight .vi, .highlight .vm { color: #19177C }
@media (max-width: 1000px) {
    .layout { flex-direction: column; gap: 0; padding: 20px 14px 80px; }
    .toc-sidebar { position: static; width: auto; flex: none; max-height: none; margin-bottom: 20px; }
    .content { max-width: 100%; }
}
@media (max-width: 768px) {
    .feature-list { grid-template-columns: 1fr; }
    .back-to-top { width: 40px; height: 40px; bottom: 20px; right: 20px; }
}
'''

JS = r'''
// -------- 主题切换 --------
(function () {
    var root = document.documentElement;
    var themeBtn = document.getElementById('themeToggle');
    var saved = null;
    try { saved = localStorage.getItem('md2html-theme'); } catch (e) {}
    var prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
    var theme = saved || (prefersDark ? 'dark' : 'light');
    function applyTheme(t) {
        root.setAttribute('data-theme', t);
        if (themeBtn) themeBtn.textContent = (t === 'dark') ? '\u2600' : '\u263D';
    }
    applyTheme(theme);
    if (themeBtn) {
        themeBtn.addEventListener('click', function () {
            theme = (root.getAttribute('data-theme') === 'dark') ? 'light' : 'dark';
            try { localStorage.setItem('md2html-theme', theme); } catch (e) {}
            applyTheme(theme);
        });
    }

    // -------- 大纲折叠 --------
    var collapseBtn = document.getElementById('tocCollapse');
    var showBtn = document.getElementById('tocToggle');
    var collapsed = false;
    try { collapsed = localStorage.getItem('md2html-toc-collapsed') === '1'; } catch (e) {}
    function applyCollapse(c) {
        document.body.classList.toggle('toc-collapsed', c);
        try { localStorage.setItem('md2html-toc-collapsed', c ? '1' : '0'); } catch (e) {}
    }
    applyCollapse(collapsed);
    if (collapseBtn) collapseBtn.addEventListener('click', function () { applyCollapse(true); });
    if (showBtn) showBtn.addEventListener('click', function () { applyCollapse(false); });

    // -------- 大纲滚动高亮 + 点击跳转 --------
    var links = Array.prototype.slice.call(document.querySelectorAll('.toc-list a[data-target]'));
    var targets = links.map(function (a) { return document.getElementById(a.getAttribute('data-target')); });
    function spy() {
        var pos = window.scrollY + 140;
        var current = -1;
        for (var i = 0; i < targets.length; i++) {
            if (targets[i] && targets[i].offsetTop <= pos) current = i;
        }
        if (current === -1 && targets.length) current = 0;
        links.forEach(function (a, i) { a.classList.toggle('active', i === current); });
    }
    window.addEventListener('scroll', spy, { passive: true });
    window.addEventListener('resize', spy);
    spy();
    links.forEach(function (a) {
        a.addEventListener('click', function (e) {
            e.preventDefault();
            var el = document.getElementById(this.getAttribute('data-target'));
            if (el) {
                var y = el.getBoundingClientRect().top + window.scrollY - 80;
                window.scrollTo({ top: y, behavior: 'smooth' });
                if (history.replaceState) history.replaceState(null, '', '#' + this.getAttribute('data-target'));
            }
        });
    });

    // -------- 返回顶部 --------
    var backToTopBtn = document.getElementById('backToTop');
    if (backToTopBtn) {
        window.addEventListener('scroll', function () {
            backToTopBtn.classList.toggle('show', window.pageYOffset > 300);
        });
        backToTopBtn.addEventListener('click', function () {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }
})();

// -------- 代码复制 --------
function copyCode(id, btn) {
    var codeElement = document.getElementById(id);
    var textArea = document.createElement('textarea');
    textArea.value = codeElement.textContent;
    document.body.appendChild(textArea);
    textArea.select();
    try {
        var successful = document.execCommand('copy');
        if (successful) {
            btn.textContent = '已复制!';
            btn.style.backgroundColor = '#2ecc71';
            setTimeout(function () {
                btn.textContent = '复制';
                btn.style.backgroundColor = '';
                btn.style.transform = '';
                btn.style.boxShadow = '';
            }, 2000);
        }
    } catch (err) { console.error('复制失败:', err); }
    document.body.removeChild(textArea);
}
function animateButton(btn) { btn.style.transform = 'translateY(-3px)'; btn.style.boxShadow = '0 4px 8px rgba(0,0,0,0.2)'; }
function resetButton(btn) { btn.style.transform = ''; btn.style.boxShadow = ''; }
function animateFeature(item) { item.style.transform = 'translateY(-5px) scale(1.02)'; item.style.boxShadow = '0 8px 16px rgba(0,0,0,0.1)'; item.style.zIndex = '2'; }
function resetFeature(item) { item.style.transform = ''; item.style.boxShadow = ''; item.style.zIndex = ''; }
'''

HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="zh-CN" data-theme="__THEME__">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>__TITLE__</title>
    <style>
__CSS__
    </style>
</head>
<body class="__BODYCLASS__">
    <button class="toc-toggle" id="tocToggle" title="显示大纲">&#9776;</button>
    <button class="theme-toggle" id="themeToggle" title="切换主题（浅色/深色）">&#9789;</button>

    <div class="layout">
        <aside class="toc-sidebar" id="tocSidebar">
            <div class="toc-head"><span>本页总览</span><button class="toc-collapse" id="tocCollapse" title="折叠大纲">&laquo;</button></div>
__TOC__
        </aside>
        <main class="content">
__CONTENT__
        </main>
    </div>

    <div class="back-to-top" id="backToTop" title="返回顶部">&#8593;</div>

    <script>
__JS__
    </script>
</body>
</html>
'''


def generate_html_template(content, toc_html, title="API文档", theme="light"):
    body_class = "" if toc_html else "no-toc"
    html = HTML_TEMPLATE
    html = html.replace("__CSS__", CSS)
    html = html.replace("__JS__", JS)
    html = html.replace("__TOC__", toc_html or "")
    html = html.replace("__CONTENT__", content)
    html = html.replace("__TITLE__", title)
    html = html.replace("__THEME__", theme)
    html = html.replace("__BODYCLASS__", body_class)
    return html


# ============================================================
#  转换主流程
# ============================================================
def convert_file(input_file, output_file, toc_depth=3, theme="light"):
    with open(input_file, 'r', encoding='utf-8') as f:
        md_content = f.read()

    title = "API文档"
    for line in md_content.split('\n'):
        if line.startswith('# '):
            title = line[2:].strip()
            break

    html_content = process_markdown(md_content)
    soup, toc_html = enhance_content(html_content, toc_depth=toc_depth)
    rewrite_links(soup)

    full_html = generate_html_template(str(soup), toc_html, title, theme)

    out_dir = os.path.dirname(os.path.abspath(output_file))
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir, exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(full_html)

    print(f"成功将 {input_file} 转换为 {output_file}")


def convert_all(input_dir, out_dir=None, toc_depth=3, theme="light"):
    md_files = glob.glob(os.path.join(input_dir, '**', '*.md'), recursive=True)
    md_files += glob.glob(os.path.join(input_dir, '**', '*.markdown'), recursive=True)
    if not md_files:
        print(f"目录 {input_dir} 下没有找到 .md 文件")
        return
    count = 0
    for md in md_files:
        rel = os.path.relpath(md, input_dir)
        target_root = out_dir if out_dir else input_dir
        out = os.path.splitext(os.path.join(target_root, rel))[0] + '.html'
        try:
            convert_file(md, out, toc_depth=toc_depth, theme=theme)
            count += 1
        except Exception as e:
            print(f"转换失败 {md}: {e}")
    print(f"共转换 {count} 个文件")


def main():
    parser = argparse.ArgumentParser(
        description='Markdown转HTML工具 - 支持代码高亮、自定义区块、自动大纲和文件跳转',
        epilog='示例: python mdapi2html.py input.md output.html'
    )
    parser.add_argument('input', nargs='?', help='输入 Markdown 文件或目录')
    parser.add_argument('output', nargs='?', help='输出 HTML 文件（或目录模式下用 --outdir）')
    parser.add_argument('--toc-depth', type=int, default=3, help='大纲提取层级，默认 3（h1-h3）')
    parser.add_argument('--theme', choices=['light', 'dark', 'auto'], default='light',
                        help='默认主题，默认 light')
    parser.add_argument('--all', action='store_true', help='批量转换目录下所有 .md')
    parser.add_argument('--outdir', default=None, help='批量模式输出目录')

    args = parser.parse_args()

    input_file = args.input
    output_file = args.output

    if not input_file:
        print("请提供输入和输出文件路径")
        print("用法: python mdapi2html.py [输入文件] [输出文件]")
        input_file = input("输入文件路径(如: input.md): ").strip()
        output_file = input("输出文件路径(如: output.html): ").strip()

    if not os.path.exists(input_file):
        print(f"错误: 输入文件 {input_file} 不存在")
        sys.exit(1)

    theme = args.theme
    if theme == 'auto':
        theme = 'light'  # 具体深浅由前端 prefers-color-scheme 决定

    if args.all or os.path.isdir(input_file):
        out_dir = args.outdir or (output_file if output_file and not output_file.lower().endswith('.html') else None)
        convert_all(input_file, out_dir=out_dir, toc_depth=args.toc_depth, theme=theme)
    else:
        if not output_file:
            output_file = os.path.splitext(input_file)[0] + '.html'
        convert_file(input_file, output_file, toc_depth=args.toc_depth, theme=theme)


if __name__ == "__main__":
    main()
