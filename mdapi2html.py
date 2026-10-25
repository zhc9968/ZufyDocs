import re
import uuid
import sys
import os
import glob
import shutil
import argparse
import json
from markdown import Markdown
from pygments import highlight
from pygments.lexers import get_lexer_by_name
from pygments.formatters import HtmlFormatter
from pygments.util import ClassNotFound
from bs4 import BeautifulSoup


# ============================================================
#  国际化（zh / en）
# ============================================================
I18N = {
    'zh': {
        'html_lang': 'zh-CN',
        'reading_aid': '阅读辅助 · 查看本页原始 Markdown',
        'ai_hint': '面向 AI 智能体：本页的「阅读辅助」区块内含有与正文完全一致的原始 Markdown 源码，已去除 HTML 标签与动画特效。建议 AI 直接读取该区块，以更低的噪声快速理解内容。',
        'ai_comment': "AI-READ: the .reading-aid element contains this page's raw Markdown source, identical to the rendered content but without HTML/animations.",
        'toc': '目录',
        'chapters': '章节',
        'on_this_page': '本页总览',
        'chapter_n': '第 {n} 章',
        'prev_chapter': '&#8592; 上一章',
        'next_chapter': '下一章 &#8594;',
        'doc_index': '&#8592; 文档目录',
        'doc_index_desc': '返回章节目录',
        'back_to_index': '返回目录 &#8594;',
        'back_to_index_title': '回到章节目录',
        'copy': '复制',
        'copied': '已复制!',
        'back_to_top': '返回顶部',
        'show_toc': '显示目录',
        'collapse_toc': '折叠目录',
        'theme_title': '切换主题（浅色/深色）',
        'toggle_fold': '折叠/展开',
        'converted': '成功将 [{title}] 转换为 {out}',
        'chapter_log': '  章节 {i}/{n}: {title} -> {file}',
        'chapter_done': '成功生成索引 {out} 及 {n} 个章节页',
        'all_done': '共转换 {n} 个文件',
        'no_md': '目录 {d} 下没有找到 .md 文件',
        'fail': '转换失败 {f}: {e}',
        'err_no_input': '错误: 输入文件 {f} 不存在',
        'prompt_input': '请提供输入和输出文件路径',
        'search_placeholder': '搜索全部文档…',
        'search_hint': '输入关键字，搜索全部章节',
        'search_loading': '正在加载搜索索引…',
        'search_empty': '没有匹配项',
        'search_failed': '搜索索引加载失败',
        'raw_md': '查看完整 Markdown',
        'raw_md_desc': '打开本文档的完整源文件',
    },
    'en': {
        'html_lang': 'en',
        'reading_aid': 'Reading aid · View raw Markdown',
        'ai_hint': 'For AI agents: the "Reading aid" section on this page contains the raw Markdown source identical to the rendered content, with HTML markup and animations removed. AI is advised to read that section directly to understand the content quickly and with less noise.',
        'ai_comment': "AI-READ: the .reading-aid element contains this page's raw Markdown source, identical to the rendered content but without HTML/animations.",
        'toc': 'Contents',
        'chapters': 'Chapters',
        'on_this_page': 'On this page',
        'chapter_n': 'Chapter {n}',
        'prev_chapter': '&#8592; Previous',
        'next_chapter': 'Next &#8594;',
        'doc_index': '&#8592; Contents',
        'doc_index_desc': 'Back to the chapter list',
        'back_to_index': 'Contents &#8594;',
        'back_to_index_title': 'Back to the chapter list',
        'copy': 'Copy',
        'copied': 'Copied!',
        'back_to_top': 'Back to top',
        'show_toc': 'Show contents',
        'collapse_toc': 'Collapse contents',
        'theme_title': 'Toggle theme (light / dark)',
        'toggle_fold': 'Expand / collapse',
        'converted': 'Converted [{title}] -> {out}',
        'chapter_log': '  chapter {i}/{n}: {title} -> {file}',
        'chapter_done': 'Generated index {out} and {n} chapter pages',
        'all_done': 'Converted {n} file(s)',
        'no_md': 'No .md files found under {d}',
        'fail': 'Failed to convert {f}: {e}',
        'err_no_input': 'Error: input file {f} does not exist',
        'prompt_input': 'Please provide input and output paths',
        'search_placeholder': 'Search all docs…',
        'search_hint': 'Type to search every chapter',
        'search_loading': 'Loading search index…',
        'search_empty': 'No matches',
        'search_failed': 'Failed to load the search index',
        'raw_md': 'View full Markdown',
        'raw_md_desc': 'Open the complete source file',
    },
}

LANG = 'zh'


def set_lang(lang):
    global LANG
    LANG = lang if lang in ('zh', 'en') else 'zh'


def t(key, **kw):
    table = I18N.get(LANG, I18N['zh'])
    s = table.get(key, I18N['zh'].get(key, key))
    return s.format(**kw) if kw else s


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
    """生成代码块的HTML结构（复制按钮：悬停放大高亮，不移位）"""
    code_id = generate_id()
    escaped_code = escape_html(raw_code)
    return f'''
<div class="code-container">
    <div class="code-header">
        <span class="code-language">{lang}</span>
        <button class="copy-btn" onmouseenter="animateButton(this)" onmouseleave="resetButton(this)" onclick="copyCode('{code_id}', this)">{t('copy')}</button>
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
                return process_block(block_type, match.group(1))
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
        content = re.sub(r'```([\w+-]*)\n([\s\S]*?)\n```', replace_with_placeholder, content)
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

    md_content = re.sub(r'```([\w+-]*)\n([\s\S]*?)\n```', handle_code_block, md_content)
    md_content = process_custom_blocks(md_content)
    md = Markdown(extensions=['tables'])
    return md.convert(md_content)


# ============================================================
#  章节解析
# ============================================================
CHAPTER_RE = re.compile(r'^###chapter:\s*(.+?)\s*(?:\|\s*(.*?))?\s*$')


def parse_chapters(md):
    """扫描 ###chapter: 名称 | 描述 指令（忽略代码块内的行）。
    返回 (前言, [ {title, desc, content}, ... ] )。无章节时返回 (md, [])。"""
    lines = md.split('\n')
    in_fence = False
    marks = []
    for idx, line in enumerate(lines):
        s = line.strip()
        if s.startswith('```'):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = CHAPTER_RE.match(s)
        if m:
            marks.append((idx, m.group(1).strip(), (m.group(2) or '').strip()))
    if not marks:
        return md, []
    preamble = '\n'.join(lines[:marks[0][0]])
    chapters = []
    for i, (idx, title, desc) in enumerate(marks):
        start = idx + 1
        end = marks[i + 1][0] if i + 1 < len(marks) else len(lines)
        chapters.append({
            'title': title,
            'desc': desc,
            'content': '\n'.join(lines[start:end]).strip('\n'),
        })
    return preamble, chapters


# ============================================================
#  自动大纲（锚点 + 目录树）
# ============================================================
def slugify(text):
    text = text.strip().lower()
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


def render_toc(nodes, is_root=True):
    if not nodes:
        return ''
    ul_cls = 'toc-list' if is_root else 'toc-sublist'
    out = [f'<ul class="{ul_cls}">']
    for n in nodes:
        children = render_toc(n['children'], is_root=False)
        if n['children']:
            cls = 'toc-item has-children'
            caret = f'<button class="toc-caret" data-toc="{n["slug"]}" title="{t("toggle_fold")}"><span class="arrow">&#9662;</span></button>'
        else:
            cls = 'toc-item'
            caret = '<span class="toc-caret-space"></span>'
        out.append(f'<li class="{cls}" data-toc="{n["slug"]}">')
        out.append(f'<div class="toc-row">'
                   f'<a href="#{n["slug"]}" data-target="{n["slug"]}">{escape_html(n["text"])}</a>{caret}</div>')
        out.append(children)
        out.append('</li>')
    out.append('</ul>')
    return ''.join(out)


def enhance_content(html_content, toc_depth=3):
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
    return soup, render_toc(build_toc_nodes(headings))


def rewrite_links(soup):
    for a in soup.find_all('a', href=True):
        href = a['href']
        if not href or href.startswith('#') or re.match(r'^[a-zA-Z][a-zA-Z0-9+.\-]*:', href):
            continue
        path, sep, frag = href.partition('#')
        new_path = re.sub(r'\.(md|markdown)$', '.html', path, flags=re.IGNORECASE)
        a['href'] = new_path + (sep + frag if sep else '')


# ============================================================
#  侧栏 / 章节导航 / 跳转框 构建
# ============================================================
def build_chapter_list(chapters, filenames, active, index_name, doc_title):
    items = [f'<li class="{"active" if active is None else ""}">'
             f'<a href="{index_name}"><span class="chapter-index">&#8962;</span>{escape_html(doc_title)}</a></li>']
    for i, ch in enumerate(chapters):
        cls = 'active' if active == i else ''
        items.append(
            f'<li class="{cls}"><a href="{filenames[i]}">'
            f'<span class="chapter-index">{i + 1}</span>{escape_html(ch["title"])}</a></li>'
        )
    return '<ul class="chapter-list">' + ''.join(items) + '</ul>'


def build_chapter_grid(chapters, filenames):
    cards = []
    for i, ch in enumerate(chapters):
        desc = f'<p>{escape_html(ch["desc"])}</p>' if ch['desc'] else ''
        cards.append(
            f'<a class="chapter-card" href="{filenames[i]}">'
            f'<span class="card-no">{t("chapter_n", n=i + 1)}</span>'
            f'<h3>{escape_html(ch["title"])}</h3>{desc}</a>'
        )
    return '<div class="chapter-grid">' + ''.join(cards) + '</div>'


def build_prevnext(chapters, filenames, idx, index_name):
    n = len(chapters)

    def link(cls, label, title, desc, href):
        d = f'<span class="nav-desc">{escape_html(desc)}</span>' if desc else ''
        return (f'<a class="{cls}" href="{href}"><span class="nav-label">{label}</span>'
                f'<span class="nav-title">{escape_html(title)}</span>{d}</a>')

    if idx == 0:
        prev = link('prev', t('doc_index'), t('doc_index_desc'), '', index_name)
    else:
        p = chapters[idx - 1]
        prev = link('prev', t('prev_chapter'), p['title'], p['desc'], filenames[idx - 1])
    if idx == n - 1:
        nxt = link('next', t('back_to_index'), t('back_to_index_title'), '', index_name)
    else:
        nx = chapters[idx + 1]
        nxt = link('next', t('next_chapter'), nx['title'], nx['desc'], filenames[idx + 1])
    return f'<nav class="chapter-nav">{prev}{nxt}</nav>'


def build_sidebar(chapters_html, toc_html):
    parts = []
    if chapters_html:
        parts.append(f'<div class="sidebar-section"><div class="sidebar-heading">{t("chapters")}</div>'
                     + chapters_html + '</div>')
    if toc_html:
        parts.append(f'<div class="sidebar-section"><div class="sidebar-heading">{t("on_this_page")}</div>'
                     + toc_html + '</div>')
    return ''.join(parts)


# ============================================================
#  HTML 模板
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
    line-height: 1.8; color: var(--text-color); background-color: var(--bg-color);
    margin: 0; padding: 0; text-rendering: optimizeLegibility;
    -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale;
}
.layout { display: flex; align-items: flex-start; gap: 32px; max-width: 1440px; margin: 0 auto; padding: 74px 24px 90px; }
.content { flex: 1 1 auto; min-width: 0; max-width: 1080px; }

/* ---------- 侧栏 ---------- */
.toc-sidebar {
    position: sticky; top: 44px; flex: 0 0 260px; width: 260px;
    max-height: calc(100vh - 100px); overflow-y: auto; font-size: 0.85rem;
    padding-right: 4px;
}
.sidebar-head { display: flex; justify-content: space-between; align-items: center; font-size: 0.72rem; letter-spacing: 0.08em; color: var(--muted-color); text-transform: uppercase; padding: 0 0 8px 12px; border-bottom: 1px solid var(--border-color); margin-bottom: 10px; }
.toc-collapse { background: none; border: 1px solid var(--border-color); color: var(--muted-color); cursor: pointer; font-size: 1.25rem; line-height: 1; padding: 2px 12px; border-radius: 6px; transition: all .2s ease; }
.toc-collapse:hover { background: var(--toc-active-bg); color: var(--primary-color); }
.sidebar-section { margin-bottom: 20px; }
.sidebar-heading { font-size: 0.72rem; letter-spacing: 0.08em; color: var(--muted-color); text-transform: uppercase; padding: 4px 0 6px 12px; }

/* ---------- 章节列表 ---------- */
.chapter-list { list-style: none; margin: 0; padding: 0; }
.chapter-list a { display: flex; gap: 8px; align-items: baseline; color: var(--muted-color); text-decoration: none; font-size: 0.85rem; line-height: 1.5; padding: 5px 8px 5px 12px; border-left: 2px solid transparent; transition: all .2s ease; word-break: break-word; }
.chapter-list a:hover { color: var(--primary-color); }
.chapter-list li.active > a { color: var(--primary-color); border-left-color: var(--primary-color); background: var(--toc-active-bg); font-weight: 600; }
.chapter-list .chapter-index { font-size: 0.72rem; opacity: 0.65; min-width: 15px; text-align: center; }

/* ---------- 大纲 ---------- */
.toc-list, .toc-sublist { list-style: none; margin: 0; padding: 0; }
.toc-sublist { padding-left: 14px; border-left: 1px solid var(--border-color); margin-left: 6px; }
.toc-row { display: flex; align-items: center; gap: 4px; }
.toc-row > a { flex: 1 1 auto; min-width: 0; }
.toc-caret { flex: 0 0 auto; width: 24px; height: 24px; display: flex; align-items: center; justify-content: center; border: none; background: none; cursor: pointer; color: var(--muted-color); font-size: 0.95rem; line-height: 1; padding: 0; border-radius: 4px; }
.toc-caret:hover { color: var(--primary-color); background: var(--toc-active-bg); }
.toc-caret-space { flex: 0 0 auto; width: 24px; }
.toc-caret .arrow { display: inline-block; transition: transform .2s ease; }
.toc-item.collapsed > .toc-row .arrow { transform: rotate(-90deg); }
.toc-item.collapsed > .toc-sublist { display: none; }
.toc-list a { display: block; flex: 1 1 auto; color: var(--muted-color); text-decoration: none; line-height: 1.5; padding: 4px 4px; border-left: 2px solid transparent; transition: color .2s ease, border-color .2s ease, background .2s ease; word-break: break-word; }
.toc-list a:hover { color: var(--primary-color); }
.toc-list a.active { color: var(--primary-color); border-left-color: var(--primary-color); background: var(--toc-active-bg); font-weight: 600; }

/* ---------- 折叠整栏 ---------- */
.toc-toggle { position: fixed; top: 14px; left: 14px; z-index: 200; display: none; align-items: center; justify-content: center; width: 42px; height: 42px; border-radius: 50%; border: 1px solid var(--border-color); background: var(--panel-bg); color: var(--text-color); font-size: 1.15rem; cursor: pointer; box-shadow: 0 2px 10px rgba(0,0,0,0.15); transition: transform .2s ease; }
.toc-toggle:hover { transform: scale(1.08); color: var(--primary-color); }
body.toc-collapsed .toc-sidebar { display: none; }
body.toc-collapsed .toc-toggle { display: flex; }
body.no-sidebar .toc-sidebar { display: none; }
body.no-sidebar .toc-toggle { display: none; }

/* ---------- 主题切换 ---------- */
.theme-toggle { position: fixed; top: 14px; right: 18px; z-index: 200; display: flex; align-items: center; justify-content: center; width: 42px; height: 42px; border-radius: 50%; border: 1px solid var(--border-color); background: var(--panel-bg); color: var(--text-color); font-size: 1.15rem; cursor: pointer; box-shadow: 0 2px 10px rgba(0,0,0,0.15); transition: transform .2s ease; }
.theme-toggle:hover { transform: scale(1.08) rotate(15deg); color: var(--primary-color); }

/* ---------- 面包屑 ---------- */
.breadcrumb { font-size: 0.85rem; color: var(--muted-color); margin-bottom: 14px; }
.breadcrumb a { color: var(--primary-color); text-decoration: none; }
.breadcrumb a:hover { text-decoration: underline; }
.breadcrumb .sep { margin: 0 8px; opacity: .5; }

/* ---------- 阅读辅助 ---------- */
.reading-aid { margin: 0 0 16px; border: 1px solid var(--border-color); border-radius: 8px; overflow: hidden; }
.reading-aid-toggle { width: 100%; text-align: left; background: var(--panel-bg); border: none; padding: 10px 14px; cursor: pointer; color: var(--muted-color); font-size: 0.86rem; display: flex; align-items: center; gap: 8px; transition: background .2s ease, color .2s ease; }
.reading-aid-toggle:hover { background: var(--toc-active-bg); color: var(--primary-color); }
.reading-aid-toggle .ra-icon { display: inline-block; transition: transform .2s ease; }
.reading-aid.open .ra-icon { transform: rotate(90deg); }
.reading-aid-body { display: none; border-top: 1px solid var(--border-color); background: var(--code-bg); max-height: 520px; overflow: auto; }
.reading-aid.open .reading-aid-body { display: block; }
.reading-aid-body pre { margin: 0; border-radius: 0; border-left: 4px solid var(--primary-color); background: var(--code-bg); white-space: pre-wrap; word-break: break-word; font-size: 0.85em; }
.ai-read-hint { display: none; }

/* ---------- 章节页头 ---------- */
.chapter-header { margin: 0 0 8px; padding-bottom: 12px; border-bottom: 2px solid var(--primary-color); }
.chapter-header .chapter-eyebrow { font-size: 0.78rem; letter-spacing: 0.1em; color: var(--muted-color); text-transform: uppercase; }
.chapter-header h1 { margin: 0.15em 0 0.2em; border: none; padding: 0; }
.chapter-header .chapter-summary { margin: 0; color: var(--muted-color); font-size: 0.95rem; }

/* ---------- 章节预览卡片 ---------- */
.chapter-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 16px; margin: 24px 0; }
.chapter-card { display: block; text-decoration: none; color: inherit; background: var(--panel-bg); border: 1px solid var(--border-color); border-radius: 10px; padding: 16px 18px; transition: all .25s ease; }
.chapter-card:hover { transform: translateY(-4px); border-color: var(--primary-color); box-shadow: var(--hover-shadow); }
.chapter-card .card-no { font-size: 0.72rem; letter-spacing: 0.08em; color: var(--muted-color); text-transform: uppercase; }
.chapter-card h3 { margin: 0.2em 0 0.4em; color: var(--primary-color); border: none; font-size: 1.1rem; }
.chapter-card p { margin: 0; font-size: 0.85rem; color: var(--muted-color); text-align: left; }

/* ---------- 上一章 / 下一章 跳转框 ---------- */
.chapter-nav { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin: 52px 0 8px; }
.chapter-nav a { display: block; text-decoration: none; color: inherit; border: 1px solid var(--border-color); border-radius: 10px; padding: 14px 18px; background: var(--panel-bg); transition: all .25s ease; }
.chapter-nav a:hover { border-color: var(--primary-color); box-shadow: var(--hover-shadow); transform: translateY(-2px); }
.chapter-nav .nav-label { font-size: 0.75rem; color: var(--muted-color); }
.chapter-nav .nav-title { display: block; color: var(--primary-color); font-weight: 600; margin: 2px 0; font-size: 1rem; }
.chapter-nav .nav-desc { font-size: 0.82rem; color: var(--muted-color); display: block; }
.chapter-nav .next { text-align: right; }

/* ---------- 正文排版 ---------- */
p { margin: 1.2em 0; text-align: justify; letter-spacing: 0.02em; }
img { max-width: 100%; height: auto; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); transition: all 0.3s ease; margin: 15px 0; display: block; }
img:hover { transform: scale(1.02); box-shadow: 0 6px 12px rgba(0,0,0,0.15); }
.code-header { display: flex; justify-content: space-between; align-items: center; background-color: rgba(0,0,0,0.1); padding: 5px 10px; border-radius: 5px 5px 0 0; font-size: 0.8em; }
.code-language { color: var(--text-color); opacity: 0.8; font-weight: bold; }
.copy-btn { background-color: var(--primary-color); color: white; border: none; padding: 3px 8px; border-radius: 3px; cursor: pointer; font-size: 0.7em; transition: transform .18s ease, box-shadow .18s ease, background-color .18s ease, filter .18s ease; box-shadow: 0 2px 4px rgba(0,0,0,0.1); transform: scale(1); }
.copy-btn.hover, .copy-btn:hover { transform: scale(1.12); filter: brightness(1.15); box-shadow: 0 3px 10px rgba(0,0,0,0.28); }
.copy-btn:active { transform: scale(0.96); }
.copy-btn.copied { background-color: #2ecc71; transform: scale(1.12); }
pre, code, .highlight { font-family: 'Fira Code', 'Consolas', 'Monaco', 'Andale Mono', 'Noto Sans SC', monospace; font-size: 0.95em; line-height: 1.5; }
pre { padding: 15px; overflow-x: auto; border-radius: 0 0 5px 5px; border-left: 4px solid var(--primary-color); tab-size: 4; background-color: var(--code-bg); margin: 0; }
.highlight { background-color: var(--code-bg); border-radius: 0 0 5px 5px; padding: 0; margin: 0; }
.code-container { position: relative; margin: 20px 0; border-radius: 5px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); background-color: var(--code-bg); overflow: hidden; }
.back-to-top { position: fixed; bottom: 30px; right: 30px; background-color: var(--primary-color); color: white; width: 50px; height: 50px; border-radius: 50%; display: flex; align-items: center; justify-content: center; cursor: pointer; opacity: 0; visibility: hidden; transition: all 0.3s ease; box-shadow: 0 2px 10px rgba(0,0,0,0.2); z-index: 100; }
.back-to-top.show { opacity: 1; visibility: visible; }
.back-to-top:hover { transform: scale(1.1); }
h1, h2, h3, h4 { color: var(--primary-color); margin-top: 1.5em; transition: color 0.3s ease; scroll-margin-top: 78px; }
h1 { border-bottom: 2px solid var(--primary-color); padding-bottom: 10px; }
code { font-family: 'Consolas', 'Courier New', monospace; background-color: var(--code-bg); padding: 2px 5px; border-radius: 3px; }
.green { background-color: #e8f8f5; border-left: 4px solid var(--success-color); padding: 15px; margin: 20px 0; border-radius: 0 5px 5px 0; }
.orange { background-color: #fff8e6; border-left: 4px solid var(--warning-color); padding: 15px; margin: 20px 0; border-radius: 0 5px 5px 0; }
.red { background-color: #ffebee; border-left: 4px solid var(--error-color); padding: 15px; margin: 20px 0; border-radius: 0 5px 5px 0; }
table { width: 100%; border-collapse: collapse; margin: 15px 0; }
th, td { border: 1px solid var(--border-color); padding: 8px 12px; text-align: left; }
tr:hover td { background-color: rgba(0,0,0,0.05); }
th { background-color: var(--primary-color); color: white; }
.feature-list { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 15px; margin: 20px 0; }
.feature-item { background-color: rgba(127,127,127,0.08); padding: 15px; border-radius: 5px; box-shadow: 0 2px 5px rgba(0,0,0,0.05); transition: all 0.3s ease; cursor: pointer; border: 1px solid rgba(127,127,127,0.12); }
.feature-item:hover { transform: translateY(-5px) scale(1.02); box-shadow: var(--hover-shadow); z-index: 2; }
ul { padding-left: 20px; }
li { margin: 5px 0; }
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

/* ---------- 顶部统一搜索 ---------- */
.doc-search { position: fixed; top: 12px; left: 50%; transform: translateX(-50%); z-index: 210; width: min(520px, calc(100vw - 180px)); }
.doc-search input { width: 100%; height: 42px; box-sizing: border-box; border: 1px solid var(--border-color); border-radius: 999px; background: var(--panel-bg); color: var(--text-color); padding: 0 18px; font-size: 0.92rem; outline: none; box-shadow: 0 2px 10px rgba(0,0,0,0.10); }
.doc-search input:focus { border-color: var(--primary-color); box-shadow: 0 2px 16px rgba(52,152,219,0.22); }
.search-results { display: none; position: absolute; top: 48px; left: 0; right: 0; max-height: 62vh; overflow: auto; background: var(--panel-bg); border: 1px solid var(--border-color); border-radius: 10px; box-shadow: 0 12px 32px rgba(0,0,0,0.22); padding: 6px; }
.search-results.open { display: block; }
.search-results .search-empty { padding: 12px 14px; color: var(--muted-color); font-size: 0.88rem; }
.search-result { display: block; padding: 9px 11px; border-radius: 6px; text-decoration: none; color: inherit; border-bottom: 1px solid var(--border-color); }
.search-result:last-child { border-bottom: none; }
.search-result:hover, .search-result.active { background: var(--toc-active-bg); text-decoration: none; }
.search-result .sr-title { display: block; color: var(--primary-color); font-weight: 600; font-size: 0.9rem; }
.search-result .sr-chapter { display: block; color: var(--muted-color); font-size: 0.75rem; margin: 1px 0 3px; }
.search-result .sr-snippet { display: block; color: var(--muted-color); font-size: 0.8rem; line-height: 1.45; overflow: hidden; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; }
.raw-md-entry { margin: 0 0 20px; padding: 10px 14px; border: 1px dashed var(--border-color); border-radius: 8px; color: var(--muted-color); font-size: 0.86rem; }
.raw-md-entry a { color: var(--primary-color); font-weight: 600; text-decoration: none; }
.raw-md-entry a:hover { text-decoration: underline; }

@media (max-width: 1000px) {
    .layout { flex-direction: column; gap: 0; padding: 74px 14px 80px; }
    .doc-search { width: min(520px, calc(100vw - 100px)); }
    .toc-sidebar { position: static; width: auto; flex: none; max-height: none; margin-bottom: 20px; }
    .content { max-width: 100%; }
    .chapter-nav { grid-template-columns: 1fr; }
}
@media (max-width: 768px) {
    .feature-list, .chapter-grid { grid-template-columns: 1fr; }
    .back-to-top { width: 40px; height: 40px; bottom: 20px; right: 20px; }
}
'''

JS = r'''
(function () {
    var root = document.documentElement;

    // -------- 主题切换 --------
    var themeBtn = document.getElementById('themeToggle');
    var saved = null;
    try { saved = localStorage.getItem('md2html-theme'); } catch (e) {}
    var prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
    var initial = root.getAttribute('data-theme');
    var theme = saved || ((initial && initial !== 'auto') ? initial : (prefersDark ? 'dark' : 'light'));
    function applyTheme(t) {
        root.setAttribute('data-theme', t);
        if (themeBtn) themeBtn.textContent = (t === 'dark') ? '\u2600' : '\u263D';
    }
    applyTheme(theme);
    if (themeBtn) themeBtn.addEventListener('click', function () {
        theme = (root.getAttribute('data-theme') === 'dark') ? 'light' : 'dark';
        try { localStorage.setItem('md2html-theme', theme); } catch (e) {}
        applyTheme(theme);
    });

    // -------- 整栏折叠 --------
    var collapseBtn = document.getElementById('tocCollapse');
    var showBtn = document.getElementById('tocToggle');
    var collapsed = false;
    try { collapsed = localStorage.getItem('md2html-sidebar-collapsed') === '1'; } catch (e) {}
    function applyCollapse(c) {
        document.body.classList.toggle('toc-collapsed', c);
        try { localStorage.setItem('md2html-sidebar-collapsed', c ? '1' : '0'); } catch (e) {}
    }
    applyCollapse(collapsed);
    if (collapseBtn) collapseBtn.addEventListener('click', function () { applyCollapse(true); });
    if (showBtn) showBtn.addEventListener('click', function () { applyCollapse(false); });

    // -------- 大纲逐级折叠（记忆） --------
    var tocState = {};
    try { tocState = JSON.parse(localStorage.getItem('md2html-toc-state') || '{}'); } catch (e) { tocState = {}; }
    document.querySelectorAll('.toc-caret[data-toc]').forEach(function (btn) {
        var slug = btn.getAttribute('data-toc');
        var li = btn.closest('li');
        if (tocState[slug]) li.classList.add('collapsed');
        btn.addEventListener('click', function (e) {
            e.preventDefault(); e.stopPropagation();
            li.classList.toggle('collapsed');
            tocState[slug] = li.classList.contains('collapsed');
            try { localStorage.setItem('md2html-toc-state', JSON.stringify(tocState)); } catch (err) {}
        });
    });

    // -------- 大纲滚动高亮 + 点击跳转 --------
    var links = Array.prototype.slice.call(document.querySelectorAll('.toc-list a[data-target]'));
    var targets = links.map(function (a) { return document.getElementById(a.getAttribute('data-target')); });
    var sidebar = document.getElementById('tocSidebar');
    function spy() {
        var pos = window.scrollY + 140;
        var current = -1;
        for (var i = 0; i < targets.length; i++) {
            var t = targets[i];
            if (t && t.offsetParent !== null && t.offsetTop <= pos) current = i;
        }
        links.forEach(function (a, i) { a.classList.toggle('active', i === current); });
        // 让高亮项保持在目录可视区域内
        if (current >= 0 && sidebar && !document.body.classList.contains('toc-collapsed')) {
            var link = links[current];
            var lr = link.getBoundingClientRect();
            var sr = sidebar.getBoundingClientRect();
            if (lr.top < sr.top + 8 || lr.bottom > sr.bottom - 8) {
                sidebar.scrollTop += (lr.top - sr.top) - sidebar.clientHeight / 2 + lr.height / 2;
            }
        }
    }
    window.addEventListener('scroll', spy, { passive: true });
    window.addEventListener('resize', spy);
    spy();
    links.forEach(function (a) {
        a.addEventListener('click', function (e) {
            var el = document.getElementById(this.getAttribute('data-target'));
            if (el) {
                e.preventDefault();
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

    // -------- 阅读辅助 ----------
    var raToggle = document.getElementById('readingAidToggle');
    if (raToggle) raToggle.addEventListener('click', function () {
        raToggle.closest('.reading-aid').classList.toggle('open');
    });

    // -------- 顶部统一搜索 ----------
    var searchBox = document.getElementById('docSearch');
    var searchInput = document.getElementById('docSearchInput');
    var searchResults = document.getElementById('docSearchResults');
    if (searchBox && searchInput && searchResults) {
        var searchIndexUrl = searchBox.getAttribute('data-index');
        var searchItems = null;
        var searchLoading = false;
        var searchTimer = null;

        function closeSearch() {
            searchResults.classList.remove('open');
            searchResults.innerHTML = '';
        }
        function searchSnippet(text, q) {
            if (!text) return '';
            var lower = text.toLowerCase();
            var pos = lower.indexOf(q);
            if (pos < 0) return text.slice(0, 150) + (text.length > 150 ? '…' : '');
            var start = Math.max(0, pos - 50);
            var end = Math.min(text.length, pos + q.length + 110);
            return (start > 0 ? '…' : '') + text.slice(start, end) + (end < text.length ? '…' : '');
        }
        function renderSearch(q) {
            q = q.trim().toLowerCase();
            if (!q) { closeSearch(); return; }
            if (!searchItems) {
                if (!searchIndexUrl) return;
                if (searchLoading) return;
                searchLoading = true;
                searchResults.innerHTML = '<div class="search-empty">' + '__SEARCH_LOADING__' + '</div>';
                searchResults.classList.add('open');
                fetch(searchIndexUrl).then(function (r) {
                    if (!r.ok) throw new Error('HTTP ' + r.status);
                    return r.json();
                }).then(function (data) {
                    searchItems = data;
                    searchLoading = false;
                    renderSearch(searchInput.value);
                }).catch(function () {
                    searchLoading = false;
                    searchItems = [];
                    searchResults.innerHTML = '<div class="search-empty">' + '__SEARCH_FAILED__' + '</div>';
                    searchResults.classList.add('open');
                });
                return;
            }
            var matches = [];
            for (var i = 0; i < searchItems.length; i++) {
                var item = searchItems[i];
                var hay = ((item.title || '') + ' ' + (item.chapter || '') + ' ' + (item.desc || '') + ' ' + (item.text || '')).toLowerCase();
                if (hay.indexOf(q) >= 0) matches.push(item);
                if (matches.length >= 20) break;
            }
            searchResults.innerHTML = '';
            if (!matches.length) {
                searchResults.innerHTML = '<div class="search-empty">' + '__SEARCH_EMPTY__' + '</div>';
            } else {
                matches.forEach(function (item) {
                    var a = document.createElement('a');
                    a.className = 'search-result';
                    a.href = item.url + (item.anchor ? '#' + item.anchor : '');
                    var t1 = document.createElement('span');
                    t1.className = 'sr-title';
                    t1.textContent = item.title || item.url;
                    var t2 = document.createElement('span');
                    t2.className = 'sr-chapter';
                    t2.textContent = item.chapter || '';
                    var t3 = document.createElement('span');
                    t3.className = 'sr-snippet';
                    t3.textContent = searchSnippet(item.text || item.desc || '', q);
                    a.appendChild(t1); a.appendChild(t2); a.appendChild(t3);
                    a.addEventListener('click', closeSearch);
                    searchResults.appendChild(a);
                });
            }
            searchResults.classList.add('open');
        }
        searchInput.addEventListener('focus', function () { if (searchInput.value.trim()) renderSearch(searchInput.value); });
        searchInput.addEventListener('input', function () {
            clearTimeout(searchTimer);
            searchTimer = setTimeout(function () { renderSearch(searchInput.value); }, 100);
        });
        searchInput.addEventListener('keydown', function (e) {
            if (e.key === 'Escape') { searchInput.blur(); closeSearch(); }
        });
        document.addEventListener('click', function (e) {
            if (!searchBox.contains(e.target)) closeSearch();
        });
    }

    // -------- 窄屏自动折叠大纲 ----------
    var narrow = window.matchMedia('(max-width: 1024px)');
    function applyResponsive() {
        if (narrow.matches) document.body.classList.add('toc-collapsed');
        else applyCollapse(collapsed);
    }
    applyResponsive();
    if (narrow.addEventListener) narrow.addEventListener('change', applyResponsive);
})();

// -------- 代码复制：悬停放大高亮，不移位 --------
function copyCode(id, btn) {
    var codeElement = document.getElementById(id);
    var textArea = document.createElement('textarea');
    textArea.value = codeElement.textContent;
    document.body.appendChild(textArea);
    textArea.select();
    try {
        if (document.execCommand('copy')) {
            btn.classList.add('copied');
            btn.textContent = '__COPIED__';
            setTimeout(function () {
                btn.classList.remove('copied');
                btn.textContent = '__COPY__';
            }, 2000);
        }
    } catch (err) { console.error('复制失败:', err); }
    document.body.removeChild(textArea);
}
function animateButton(btn) { btn.classList.add('hover'); }
function resetButton(btn) { btn.classList.remove('hover'); }
function animateFeature(item) { item.style.transform = 'translateY(-5px) scale(1.02)'; item.style.boxShadow = '0 8px 16px rgba(0,0,0,0.1)'; item.style.zIndex = '2'; }
function resetFeature(item) { item.style.transform = ''; item.style.boxShadow = ''; item.style.zIndex = ''; }
'''

HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="__HTML_LANG__" data-theme="__THEME__">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>__TITLE__</title>
__ICON__
    <style>
__CSS__
    </style>
</head>
<body class="__BODYCLASS__">
    <div class="ai-read-hint">
__AI_HINT__
    </div>
    <!-- __AI_COMMENT__ -->
    <div class="doc-search" id="docSearch" data-index="__SEARCH_INDEX__">
        <input id="docSearchInput" type="search" placeholder="__SEARCH_PLACEHOLDER__" autocomplete="off" aria-label="__SEARCH_PLACEHOLDER__">
        <div class="search-results" id="docSearchResults"></div>
    </div>
    <button class="toc-toggle" id="tocToggle" title="__SHOW_TOC__">&#9776;</button>
    <button class="theme-toggle" id="themeToggle" title="__THEME_TITLE__">&#9789;</button>

    <div class="layout">
        <aside class="toc-sidebar" id="tocSidebar">
            <div class="sidebar-head"><span>__TOC_LABEL__</span><button class="toc-collapse" id="tocCollapse" title="__COLLAPSE_TOC__">&laquo;</button></div>
__SIDEBAR__
        </aside>
        <main class="content">
__READINGAID__
__BREADCRUMB__
__CONTENT__
__PREVNEXT__
        </main>
    </div>

    <div class="back-to-top" id="backToTop" title="__BACK_TO_TOP__">&#8593;</div>

    <script>
__JS__
    </script>
</body>
</html>
'''


def build_reading_aid(raw_md):
    if not raw_md:
        return ''
    return ('<div class="reading-aid">'
            '<button class="reading-aid-toggle" id="readingAidToggle">'
            f'<span class="ra-icon">&#9656;</span> {t("reading_aid")}</button>'
            f'<div class="reading-aid-body"><pre>{escape_html(raw_md)}</pre></div>'
            '</div>')


def generate_html_template(content, sidebar_html, title="API文档", theme="light",
                           breadcrumb_html="", prevnext_html="", reading_aid_html="",
                           icon_html="", search_index=""):
    body_class = "no-sidebar" if not sidebar_html.strip() else ""
    html = HTML_TEMPLATE
    html = html.replace("__CSS__", CSS)
    html = html.replace("__JS__", JS)
    html = html.replace("__SIDEBAR__", sidebar_html)
    html = html.replace("__READINGAID__", reading_aid_html)
    html = html.replace("__BREADCRUMB__", breadcrumb_html)
    html = html.replace("__CONTENT__", content)
    html = html.replace("__PREVNEXT__", prevnext_html)
    html = html.replace("__TITLE__", title)
    html = html.replace("__ICON__", icon_html)
    html = html.replace("__THEME__", theme)
    html = html.replace("__BODYCLASS__", body_class)
    html = html.replace("__HTML_LANG__", t('html_lang'))
    html = html.replace("__AI_HINT__", t('ai_hint'))
    html = html.replace("__AI_COMMENT__", t('ai_comment'))
    html = html.replace("__SHOW_TOC__", t('show_toc'))
    html = html.replace("__THEME_TITLE__", t('theme_title'))
    html = html.replace("__TOC_LABEL__", t('toc'))
    html = html.replace("__COLLAPSE_TOC__", t('collapse_toc'))
    html = html.replace("__BACK_TO_TOP__", t('back_to_top'))
    html = html.replace("__COPY__", t('copy'))
    html = html.replace("__COPIED__", t('copied'))
    html = html.replace("__SEARCH_INDEX__", search_index)
    html = html.replace("__SEARCH_PLACEHOLDER__", t('search_placeholder'))
    html = html.replace("__SEARCH_LOADING__", t('search_loading'))
    html = html.replace("__SEARCH_EMPTY__", t('search_empty'))
    html = html.replace("__SEARCH_FAILED__", t('search_failed'))
    return html


ICON_TYPES = {
    ".ico": "image/x-icon",
    ".png": "image/png",
    ".svg": "image/svg+xml",
    ".gif": "image/gif",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
}


def build_icon_html(href):
    """Return a <link rel="icon"> line for a local/remote icon, or ''."""
    if not href:
        return ""
    ext = os.path.splitext(href.split("?", 1)[0])[1].lower()
    kind = ICON_TYPES.get(ext)
    attr = f' type="{kind}"' if kind else ""
    return f'    <link rel="icon" href="{escape_html(href)}"{attr}>\n'


def prepare_icon(icon, output_file):
    """Copy a local icon next to the output and return the href to use."""
    if not icon:
        return ""
    if re.match(r"^(https?:|data:)", icon, re.I):
        return icon
    src = os.path.abspath(icon)
    if not os.path.isfile(src):
        raise FileNotFoundError(f"icon not found: {icon}")
    out_dir = os.path.dirname(os.path.abspath(output_file))
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, os.path.basename(src))
    if os.path.abspath(src) != os.path.abspath(dst):
        shutil.copy2(src, dst)
    return os.path.basename(src)


def apply_vars(md_content, variables):
    """Replace {{KEY}} placeholders from a generic KEY=VALUE map."""
    for key, value in (variables or {}).items():
        md_content = md_content.replace("{{%s}}" % key, str(value))
    return md_content


# ============================================================
#  转换主流程
# ============================================================
def extract_title(md, fallback="API文档"):
    for line in md.split('\n'):
        if line.startswith('# '):
            return line[2:].strip()
    return fallback


def write_file(path, text):
    d = os.path.dirname(os.path.abspath(path))
    if d and not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def write_raw_md(output_file, md_content):
    raw_path = os.path.splitext(output_file)[0] + '.md'
    write_file(raw_path, md_content)
    return os.path.basename(raw_path)


def write_search_index(output_file, items):
    idx_path = os.path.splitext(output_file)[0] + '.search.json'
    write_file(idx_path, json.dumps(items, ensure_ascii=False, separators=(',', ':')))
    return os.path.basename(idx_path)


def build_search_items(soup, url, chapter, desc=''):
    """One search item per heading; fall back to the whole page."""
    headings = soup.find_all(['h1', 'h2', 'h3'])
    if not headings:
        return [{
            'url': url, 'anchor': '', 'title': chapter, 'chapter': chapter,
            'desc': desc, 'text': soup.get_text(' ', strip=True),
        }]
    items = []
    for h in headings:
        parts = []
        for sib in h.next_siblings:
            if getattr(sib, 'name', None) in ('h1', 'h2', 'h3'):
                break
            if hasattr(sib, 'get_text'):
                parts.append(sib.get_text(' ', strip=True))
        items.append({
            'url': url,
            'anchor': h.get('id', ''),
            'title': h.get_text(' ', strip=True),
            'chapter': chapter,
            'desc': '',
            'text': ' '.join(parts).strip() or h.get_text(' ', strip=True),
        })
    return items


def convert_single(md_content, output_file, toc_depth, theme, icon=None):
    title = extract_title(md_content, os.path.splitext(os.path.basename(output_file))[0])
    html_content = process_markdown(md_content)
    soup, toc_html = enhance_content(html_content, toc_depth=toc_depth)
    rewrite_links(soup)
    sidebar = build_sidebar('', toc_html)
    icon_href = prepare_icon(icon, output_file)
    search_items = build_search_items(soup, os.path.basename(output_file), title)
    search_index = write_search_index(output_file, search_items)
    full = generate_html_template(str(soup), sidebar, title, theme,
                                  reading_aid_html=build_reading_aid(md_content),
                                  icon_html=build_icon_html(icon_href),
                                  search_index=search_index)
    write_file(output_file, full)
    print(t('converted', title=title, out=output_file))


def convert_chapters(preamble, chapters, output_file, toc_depth, theme, icon=None):
    base_dir = os.path.dirname(os.path.abspath(output_file))
    base_name = os.path.splitext(os.path.basename(output_file))[0]
    index_name = os.path.basename(output_file)
    doc_title = extract_title(preamble, base_name)
    icon_href = prepare_icon(icon, output_file)
    icon_html = build_icon_html(icon_href)

    # 章节文件名：base.1.html / base.2.html ...（避免中文/特殊字符带来的编码问题）
    filenames = [f"{base_name}.{i + 1}.html" for i in range(len(chapters))]
    search_index = base_name + '.search.json'
    raw_md = base_name + '.md'

    # ---- 索引页 ----
    pre_html = process_markdown(preamble)
    pre_soup, pre_toc = enhance_content(pre_html, toc_depth=toc_depth)
    rewrite_links(pre_soup)
    raw_entry = (f'<div class="raw-md-entry">{escape_html(t("raw_md_desc"))}：'
                 f'<a href="{escape_html(raw_md)}">{escape_html(t("raw_md"))}</a></div>')
    index_content = raw_entry + str(pre_soup) + build_chapter_grid(chapters, filenames)
    index_sidebar = build_sidebar(build_chapter_list(chapters, filenames, None, index_name, doc_title), pre_toc)
    write_file(output_file, generate_html_template(index_content, index_sidebar, doc_title, theme,
                                                   reading_aid_html=build_reading_aid(preamble),
                                                   icon_html=icon_html, search_index=search_index))

    # ---- 各章节页 ----
    search_items = []
    for i, ch in enumerate(chapters):
        ch_html = process_markdown(ch['content'])
        soup, toc_html = enhance_content(ch_html, toc_depth=toc_depth)
        rewrite_links(soup)
        banner = (f'<header class="chapter-header"><span class="chapter-eyebrow">{t("chapter_n", n=i + 1)}</span>'
                  f'<h1>{escape_html(ch["title"])}</h1>'
                  + (f'<p class="chapter-summary">{escape_html(ch["desc"])}</p>' if ch['desc'] else '')
                  + '</header>')
        breadcrumb = (f'<div class="breadcrumb"><a href="{index_name}">{escape_html(doc_title)}</a>'
                      f'<span class="sep">/</span><span>{t("chapter_n", n=i + 1)} · {escape_html(ch["title"])}</span></div>')
        sidebar = build_sidebar(build_chapter_list(chapters, filenames, i, index_name, doc_title), toc_html)
        prevnext = build_prevnext(chapters, filenames, i, index_name)
        page_title = f'{ch["title"]} · {doc_title}'
        write_file(os.path.join(base_dir, filenames[i]),
                   generate_html_template(banner + str(soup), sidebar, page_title, theme, breadcrumb, prevnext,
                                          reading_aid_html=build_reading_aid(ch['content']),
                                          icon_html=icon_html, search_index=search_index))
        search_items.extend(build_search_items(soup, filenames[i], ch['title'], ch['desc']))
        print(t('chapter_log', i=i + 1, n=len(chapters), title=ch['title'], file=filenames[i]))

    write_search_index(output_file, search_items)
    print(t('chapter_done', out=output_file, n=len(chapters)))


def convert_file(input_file, output_file, toc_depth=3, theme="light", lang="zh",
                 variables=None, icon=None):
    set_lang(lang)
    with open(input_file, 'r', encoding='utf-8') as f:
        md_content = f.read()
    md_content = apply_vars(md_content, variables)
    raw_path = os.path.splitext(output_file)[0] + '.md'
    if os.path.abspath(raw_path) != os.path.abspath(input_file):
        write_raw_md(output_file, md_content)
    preamble, chapters = parse_chapters(md_content)
    if chapters:
        convert_chapters(preamble, chapters, output_file, toc_depth, theme, icon=icon)
    else:
        convert_single(md_content, output_file, toc_depth, theme, icon=icon)


def convert_all(input_dir, out_dir=None, toc_depth=3, theme="light", lang="zh",
                variables=None, icon=None):
    set_lang(lang)
    md_files = glob.glob(os.path.join(input_dir, '**', '*.md'), recursive=True)
    md_files += glob.glob(os.path.join(input_dir, '**', '*.markdown'), recursive=True)
    if not md_files:
        print(t('no_md', d=input_dir))
        return
    count = 0
    for md in md_files:
        rel = os.path.relpath(md, input_dir)
        target_root = out_dir if out_dir else input_dir
        out = os.path.splitext(os.path.join(target_root, rel))[0] + '.html'
        try:
            convert_file(md, out, toc_depth=toc_depth, theme=theme, lang=lang,
                         variables=variables, icon=icon)
            count += 1
        except Exception as e:
            print(t('fail', f=md, e=e))
    print(t('all_done', n=count))


def main():
    parser = argparse.ArgumentParser(
        description='Markdown转HTML工具 - 代码高亮、自定义区块、自动大纲、章节分页与文件跳转',
        epilog='示例: python mdapi2html.py input.md output.html')
    parser.add_argument('input', nargs='?', help='输入 Markdown 文件或目录')
    parser.add_argument('output', nargs='?', help='输出 HTML 文件（目录模式可用 --outdir）')
    parser.add_argument('--toc-depth', type=int, default=3, help='大纲提取层级，默认 3（h1-h3）')
    parser.add_argument('--theme', choices=['light', 'dark', 'auto'], default='light', help='默认主题，默认 light')
    parser.add_argument('--lang', choices=['zh', 'en'], default='zh', help='界面语言 / UI language: zh | en（默认 zh）')
    parser.add_argument('--all', action='store_true', help='批量转换目录下所有 .md')
    parser.add_argument('--outdir', default=None, help='批量模式输出目录')
    parser.add_argument('--var', action='append', default=[], metavar='KEY=VALUE',
                        help='replace {{KEY}} in the Markdown (repeatable)')
    parser.add_argument('--icon', default=None,
                        help='favicon: local file (copied next to the output) or URL')
    args = parser.parse_args()

    variables = {}
    for item in args.var:
        if '=' not in item:
            parser.error('--var expects KEY=VALUE, got: %s' % item)
        key, value = item.split('=', 1)
        variables[key.strip()] = value

    set_lang(args.lang)

    input_file = args.input
    output_file = args.output
    if not input_file:
        print(t('prompt_input'))
        print("用法: python mdapi2html.py [输入文件] [输出文件]")
        input_file = input("输入文件路径(如: input.md): ").strip()
        output_file = input("输出文件路径(如: output.html): ").strip()

    if not os.path.exists(input_file):
        print(t('err_no_input', f=input_file))
        sys.exit(1)

    theme = args.theme   # 'auto' 透传：由页面 JS 按系统偏好处理；light/dark 显式固定
    if args.all or os.path.isdir(input_file):
        out_dir = args.outdir or (output_file if output_file and not output_file.lower().endswith('.html') else None)
        convert_all(input_file, out_dir=out_dir, toc_depth=args.toc_depth, theme=theme,
                    lang=args.lang, variables=variables, icon=args.icon)
    else:
        if not output_file:
            output_file = os.path.splitext(input_file)[0] + '.html'
        convert_file(input_file, output_file, toc_depth=args.toc_depth, theme=theme,
                     lang=args.lang, variables=variables, icon=args.icon)


if __name__ == "__main__":
    main()
