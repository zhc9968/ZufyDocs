import re
import uuid
import sys
import os
import glob
import shutil
import argparse
import json
import copy
import posixpath
import urllib.parse
import hashlib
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
        'search_updating': '正在更新搜索索引…',
        'search_empty': '没有匹配项',
        'search_failed': '搜索索引加载失败',
        'raw_md': '查看完整 Markdown',
        'raw_md_desc': '打开本文档的完整源文件',
        'site_home': '文档首页',
        'site_search': '搜索文档',
        'site_search_hint': '输入关键字，搜索全部页面',
        'site_search_shortcut': 'Ctrl K',
        'site_copy_markdown': '复制 Markdown',
        'site_download_markdown': '下载 Markdown',
        'site_previous': '上一篇',
        'site_next': '下一篇',
        'site_toc': '本页目录',
        'site_open_nav': '打开导航',
        'site_close_nav': '关闭导航',
        'site_collapse_nav': '收起侧边栏',
        'site_expand_nav': '展开侧边栏',
        'site_resize_nav': '调整侧边栏宽度',
        'site_repo': '项目仓库',
        'site_pages': '篇文档',
        'site_start': '开始阅读',
        'site_browse': '按主题浏览',
        'site_sections': '从概念到实现',
        'site_built': '由 ZufyDocs 生成',
        'site_error': '站点构建失败: {e}',
        'site_done': '站点构建完成: {n} 个页面 -> {out}',
        'site_no_pages': '站点配置中没有任何文档页面',
        'site_settings': '站点设置',
        'site_open_settings': '打开站点设置',
        'site_close_settings': '关闭站点设置',
        'site_setting_reading': '显示阅读辅助',
        'site_setting_reading_desc': '在每页顶部提供原始 Markdown 阅读入口',
        'site_setting_wrap': '自动换行代码',
        'site_setting_wrap_desc': '长代码在正文宽度内换行，不横向滚动',
        'site_setting_motion': '启用界面动画',
        'site_setting_motion_desc': '关闭后减少侧栏、卡片和滚动动画',
        'site_setting_reset': '恢复默认设置',
        'site_setting_saved': '设置会保存在当前浏览器',
        'site_validate_failed': '发现 {n} 个本地链接或资源问题',
        'site_clean_removed': '已清理 {n} 个过期的生成文件',
        'site_variant_locale': '语言',
        'site_variant_version': '版本',
        'site_full_source': '文档源码',
        'site_full_source_open': '在新标签页打开完整 Markdown 源码',
        'image_preview': '图片预览',
        'image_preview_close': '关闭图片预览',
        'image_preview_prev': '上一张图片',
        'image_preview_next': '下一张图片',
        'image_preview_zoom_in': '放大',
        'image_preview_zoom_out': '缩小',
        'image_preview_reset': '恢复原始缩放',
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
        'search_updating': 'Updating search index…',
        'search_empty': 'No matches',
        'search_failed': 'Failed to load the search index',
        'raw_md': 'View full Markdown',
        'raw_md_desc': 'Open the complete source file',
        'site_home': 'Documentation',
        'site_search': 'Search docs',
        'site_search_hint': 'Type to search every page',
        'site_search_shortcut': 'Ctrl K',
        'site_copy_markdown': 'Copy Markdown',
        'site_download_markdown': 'Download Markdown',
        'site_previous': 'Previous',
        'site_next': 'Next',
        'site_toc': 'On this page',
        'site_open_nav': 'Open navigation',
        'site_close_nav': 'Close navigation',
        'site_collapse_nav': 'Collapse sidebar',
        'site_expand_nav': 'Expand sidebar',
        'site_resize_nav': 'Resize sidebar',
        'site_repo': 'Repository',
        'site_pages': 'pages',
        'site_start': 'Start reading',
        'site_browse': 'Browse by topic',
        'site_sections': 'From concepts to implementation',
        'site_built': 'Generated with ZufyDocs',
        'site_error': 'Site build failed: {e}',
        'site_done': 'Site generated: {n} page(s) -> {out}',
        'site_no_pages': 'The site configuration contains no documentation pages',
        'site_settings': 'Site settings',
        'site_open_settings': 'Open site settings',
        'site_close_settings': 'Close site settings',
        'site_setting_reading': 'Show reading aid',
        'site_setting_reading_desc': 'Adds the raw Markdown reading entry to each page',
        'site_setting_wrap': 'Wrap code lines',
        'site_setting_wrap_desc': 'Wrap long code lines instead of scrolling horizontally',
        'site_setting_motion': 'Enable interface motion',
        'site_setting_motion_desc': 'Turns off sidebar, card, and smooth-scroll transitions',
        'site_setting_reset': 'Restore defaults',
        'site_setting_saved': 'Settings are saved in this browser',
        'site_validate_failed': 'Found {n} local link or asset issue(s)',
        'site_clean_removed': 'Removed {n} stale generated file(s)',
        'site_variant_locale': 'Language',
        'site_variant_version': 'Version',
        'site_full_source': 'Source',
        'site_full_source_open': 'Open the complete Markdown source in a new tab',
        'image_preview': 'Image preview',
        'image_preview_close': 'Close image preview',
        'image_preview_prev': 'Previous image',
        'image_preview_next': 'Next image',
        'image_preview_zoom_in': 'Zoom in',
        'image_preview_zoom_out': 'Zoom out',
        'image_preview_reset': 'Reset zoom',
    },
}

LANG = 'zh'
GENERATED_TRACKER = None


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


def escape_attr(text):
    return escape_html(str(text)).replace('"', '&quot;').replace("'", '&#39;')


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
def process_custom_blocks(md_content, extensions=None, extension_configs=None):
    markdown_extensions = list(extensions or ['tables'])
    markdown_configs = dict(extension_configs or {})

    def process_block(block_type, content):
        content = process_all_blocks(content)
        content, code_blocks = extract_code_blocks(content)
        md = Markdown(extensions=markdown_extensions, extension_configs=markdown_configs)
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


def process_markdown(md_content, extensions=None, extension_configs=None):
    markdown_extensions = list(extensions or ['tables'])
    markdown_configs = dict(extension_configs or {})

    def handle_code_block(match):
        lang = match.group(1) or 'text'
        code = match.group(2)
        highlighted_code = highlight_code(code, lang)
        code_html, _ = generate_code_html(lang, highlighted_code, code)
        return code_html

    md_content = re.sub(r'```([\w+-]*)\n([\s\S]*?)\n```', handle_code_block, md_content)
    md_content = process_custom_blocks(md_content, markdown_extensions, markdown_configs)
    md = Markdown(extensions=markdown_extensions, extension_configs=markdown_configs)
    return md.convert(md_content)


# ============================================================
#  章节解析
# ============================================================
CHAPTER_RE = re.compile(r'^###chapter:\s*(.+?)\s*$')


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
            parts = [part.strip() for part in m.group(1).split('|')]
            marks.append((
                idx,
                parts[0] if parts else '',
                parts[1] if len(parts) > 1 else '',
                parts[2] if len(parts) > 2 else '',
            ))
    if not marks:
        return md, []
    preamble = '\n'.join(lines[:marks[0][0]])
    chapters = []
    for i, (idx, title, desc, slug) in enumerate(marks):
        start = idx + 1
        end = marks[i + 1][0] if i + 1 < len(marks) else len(lines)
        chapters.append({
            'title': title,
            'desc': desc,
            'slug': slug,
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
.chapter-card:hover { border-color: var(--primary-color); box-shadow: var(--hover-shadow); }
.chapter-card .card-no { font-size: 0.72rem; letter-spacing: 0.08em; color: var(--muted-color); text-transform: uppercase; }
.chapter-card h3 { margin: 0.2em 0 0.4em; color: var(--primary-color); border: none; font-size: 1.1rem; }
.chapter-card p { margin: 0; font-size: 0.85rem; color: var(--muted-color); text-align: left; }

/* ---------- 上一章 / 下一章 跳转框 ---------- */
.chapter-nav { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin: 52px 0 8px; }
.chapter-nav a { display: block; text-decoration: none; color: inherit; border: 1px solid var(--border-color); border-radius: 10px; padding: 14px 18px; background: var(--panel-bg); transition: all .25s ease; }
.chapter-nav a:hover { border-color: var(--primary-color); box-shadow: var(--hover-shadow); }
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
.copy-btn.hover, .copy-btn:hover { filter: brightness(1.1) saturate(1.08); box-shadow: 0 3px 10px rgba(0,0,0,0.22); }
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
.feature-item:hover { box-shadow: var(--hover-shadow); border-color: var(--primary-color); }
ul { padding-left: 20px; }
li { margin: 5px 0; }
pre { line-height: 125%; }
.highlight { background: var(--code-bg); }
.highlight .hll { background-color: #ffffcc }
.highlight .c, .highlight .ch, .highlight .cm, .highlight .cpf, .highlight .c1, .highlight .cs { color: #3D7B7B; font-style: italic }
.highlight .k, .highlight .kc, .highlight .kd, .highlight .kn, .highlight .kr, .highlight .nb, .highlight .bp { color: #008000; font-weight: bold }
.highlight .o, .highlight .ow { color: #666 }
.highlight .s, .highlight .sa, .highlight .sb, .highlight .sc, .highlight .dl, .highlight .sd, .highlight .s2, .highlight .sh, .highlight .sx, .highlight .s1, .highlight .sr { color: #BA2121 }
.highlight .m, .highlight .mb, .highlight .mf, .highlight .mh, .highlight .mi, .highlight .mo, .highlight .il { color: #666 }
.highlight .nc, .highlight .nn, .highlight .nf, .highlight .fm { color: #0000FF }
.highlight .nv, .highlight .vc, .highlight .vg, .highlight .vi, .highlight .vm { color: #19177C }
html[data-theme="dark"] .highlight .c,
html[data-theme="dark"] .highlight .ch,
html[data-theme="dark"] .highlight .cm,
html[data-theme="dark"] .highlight .cpf,
html[data-theme="dark"] .highlight .c1,
html[data-theme="dark"] .highlight .cs { color: #8fb8b5; }
html[data-theme="dark"] .highlight .k,
html[data-theme="dark"] .highlight .kc,
html[data-theme="dark"] .highlight .kd,
html[data-theme="dark"] .highlight .kn,
html[data-theme="dark"] .highlight .kr,
html[data-theme="dark"] .highlight .nb,
html[data-theme="dark"] .highlight .bp { color: #80d6a8; }
html[data-theme="dark"] .highlight .s,
html[data-theme="dark"] .highlight .sa,
html[data-theme="dark"] .highlight .sb,
html[data-theme="dark"] .highlight .sc,
html[data-theme="dark"] .highlight .dl,
html[data-theme="dark"] .highlight .sd,
html[data-theme="dark"] .highlight .s2,
html[data-theme="dark"] .highlight .sh,
html[data-theme="dark"] .highlight .sx,
html[data-theme="dark"] .highlight .s1,
html[data-theme="dark"] .highlight .sr { color: #ff9f8f; }
html[data-theme="dark"] .highlight .m,
html[data-theme="dark"] .highlight .mb,
html[data-theme="dark"] .highlight .mf,
html[data-theme="dark"] .highlight .mh,
html[data-theme="dark"] .highlight .mi,
html[data-theme="dark"] .highlight .mo,
html[data-theme="dark"] .highlight .il { color: #dfcf8a; }
html[data-theme="dark"] .highlight .nc,
html[data-theme="dark"] .highlight .nn,
html[data-theme="dark"] .highlight .nf,
html[data-theme="dark"] .highlight .fm { color: #89c8ff; }
html[data-theme="dark"] .highlight .nv,
html[data-theme="dark"] .highlight .vc,
html[data-theme="dark"] .highlight .vg,
html[data-theme="dark"] .highlight .vi,
html[data-theme="dark"] .highlight .vm { color: #b9b6ff; }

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
    try { saved = localStorage.getItem('zufydocs-theme'); } catch (e) {}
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
        try { localStorage.setItem('zufydocs-theme', theme); } catch (e) {}
        applyTheme(theme);
    });

    // -------- 整栏折叠 --------
    var collapseBtn = document.getElementById('tocCollapse');
    var showBtn = document.getElementById('tocToggle');
    var collapsed = false;
    try { collapsed = localStorage.getItem('zufydocs-sidebar-collapsed') === '1'; } catch (e) {}
    function applyCollapse(c) {
        document.body.classList.toggle('toc-collapsed', c);
        try { localStorage.setItem('zufydocs-sidebar-collapsed', c ? '1' : '0'); } catch (e) {}
    }
    applyCollapse(collapsed);
    if (collapseBtn) collapseBtn.addEventListener('click', function () { applyCollapse(true); });
    if (showBtn) showBtn.addEventListener('click', function () { applyCollapse(false); });

    // -------- 大纲逐级折叠（记忆） --------
    var tocState = {};
    try { tocState = JSON.parse(localStorage.getItem('zufydocs-toc-state') || '{}'); } catch (e) { tocState = {}; }
    document.querySelectorAll('.toc-caret[data-toc]').forEach(function (btn) {
        var slug = btn.getAttribute('data-toc');
        var li = btn.closest('li');
        if (tocState[slug]) li.classList.add('collapsed');
        btn.addEventListener('click', function (e) {
            e.preventDefault(); e.stopPropagation();
            li.classList.toggle('collapsed');
            tocState[slug] = li.classList.contains('collapsed');
            try { localStorage.setItem('zufydocs-toc-state', JSON.stringify(tocState)); } catch (err) {}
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
function animateFeature(item) { item.classList.add('hover'); }
function resetFeature(item) { item.classList.remove('hover'); }
'''

# ============================================================
#  多页文档站：布局、主题与交互
# ============================================================
SITE_CSS = r'''
html {
    /* Fluent light theme tokens mirrored from ZufyUI Theme::Light(). */
    --primary-color: #0078d6;
    --secondary-color: #005aaa;
    --text-color: #000000;
    --bg-color: #ffffff;
    --code-bg: #f3f3f3;
    --border-color: #cccccc;
    --muted-color: #5a5a5a;
    --panel-bg: #ffffff;
    --toc-active-bg: #b2d9ff;
    --theme-text: #000000;
    --theme-text-secondary: #5a5a5a;
    --theme-text-disabled: #969696;
    --theme-text-on-accent: #ffffff;
    --theme-surface: #ffffff;
    --theme-surface-alt: #f3f3f3;
    --theme-surface-raised: #ffffff;
    --theme-backdrop: #ffffff;
    --theme-control: #f3f3f3;
    --theme-control-hover: #e6e6e6;
    --theme-control-pressed: #d6d6d6;
    --theme-accent: #0078d6;
    --theme-accent-hover: #1a8ce4;
    --theme-accent-pressed: #005aaa;
    --theme-border: #999999;
    --theme-border-soft: rgba(0, 0, 0, .16);
    --theme-border-control: var(--theme-border);
    --theme-input-hover-border: var(--theme-accent);
    --theme-divider: #cccccc;
    --theme-focus: #0078d6;
    --theme-selection: #b2d9ff;
    --theme-scroll-track: rgba(230, 230, 230, .8);
    --theme-scroll-thumb: rgba(128, 128, 128, .9);
    --theme-scroll-hover: #4c4c4c;
    --site-sidebar-width: 268px;
    --site-topbar-height: 64px;
    --site-sheet-bg: var(--theme-surface);
    --site-soft-bg: var(--theme-surface-alt);
    --site-soft-blue: var(--theme-selection);
    --site-soft-blue-strong: var(--theme-selection);
    --site-shadow: 0 1px 2px rgba(0, 0, 0, .06);
    --fluent-ease: cubic-bezier(.1, .9, .2, 1);
    --fluent-fast: 80ms;
    --fluent-normal: 140ms;
    --site-acrylic: rgba(255, 255, 255, .78);
    --site-acrylic-strong: rgba(255, 255, 255, .94);
    --fluent-state-hover: var(--theme-control-hover);
    --fluent-state-pressed: var(--theme-control-pressed);
    --fluent-state-selected: var(--theme-selection);
    --fluent-selected-fg: var(--theme-text);
    --fluent-indicator: var(--theme-accent);
    --fluent-stroke-strong: var(--theme-border);
    --fluent-accent-hover: var(--theme-accent-hover);
    --fluent-accent-pressed: var(--theme-accent-pressed);
    scroll-padding-top: 92px;
}
html[data-theme="dark"] {
    /* Fluent dark theme tokens mirrored from ZufyUI Theme::Dark(). */
    --primary-color: #4cc2ff;
    --secondary-color: #28a0dc;
    --text-color: #ebebeb;
    --bg-color: #000000;
    --code-bg: #2b2b2b;
    --border-color: #464646;
    --muted-color: #b2b2b2;
    --panel-bg: #202020;
    --toc-active-bg: #264f78;
    --theme-text: #ebebeb;
    --theme-text-secondary: #b2b2b2;
    --theme-text-disabled: #787878;
    --theme-text-on-accent: #ffffff;
    --theme-surface: #202020;
    --theme-surface-alt: #2b2b2b;
    --theme-surface-raised: #323232;
    --theme-backdrop: #000000;
    --theme-control: #3a3a3a;
    --theme-control-hover: #4a4a4a;
    --theme-control-pressed: #5a5a5a;
    --theme-accent: #4cc2ff;
    --theme-accent-hover: #6ecdff;
    --theme-accent-pressed: #28a0dc;
    --theme-border: #5a5a5a;
    --theme-border-soft: rgba(255, 255, 255, .14);
    --theme-border-control: var(--theme-border);
    --theme-input-hover-border: var(--theme-accent);
    --theme-divider: #464646;
    --theme-focus: #4cc2ff;
    --theme-selection: #264f78;
    --theme-scroll-track: rgba(60, 60, 60, .78);
    --theme-scroll-thumb: rgba(130, 130, 130, .9);
    --theme-scroll-hover: #b4b4b4;
    --site-sheet-bg: var(--theme-surface);
    --site-soft-bg: var(--theme-surface-alt);
    --site-soft-blue: var(--theme-selection);
    --site-soft-blue-strong: var(--theme-selection);
    --site-shadow: 0 1px 2px rgba(0, 0, 0, .32);
    --site-acrylic: rgba(32, 32, 32, .82);
    --site-acrylic-strong: rgba(32, 32, 32, .96);
    --fluent-state-hover: var(--theme-control-hover);
    --fluent-state-pressed: var(--theme-control-pressed);
    --fluent-state-selected: var(--theme-selection);
    --fluent-selected-fg: var(--theme-text);
    --fluent-indicator: var(--theme-accent);
    --fluent-stroke-strong: var(--theme-border);
    --fluent-accent-hover: var(--theme-accent-hover);
    --fluent-accent-pressed: var(--theme-accent-pressed);
}
body.site-body {
    min-height: 100vh;
    background: var(--bg-color);
    overflow-x: hidden;
    transition: color var(--fluent-normal) var(--fluent-ease), background-color var(--fluent-normal) var(--fluent-ease);
}
.site-app { min-height: 100vh; }
.site-sidebar {
    position: fixed;
    inset: 0 auto 0 0;
    z-index: 320;
    width: var(--site-sidebar-width);
    display: flex;
    flex-direction: column;
    background: var(--site-acrylic-strong);
    border-right: 1px solid var(--border-color);
    backdrop-filter: blur(18px) saturate(135%);
    transition: transform var(--fluent-normal) var(--fluent-ease), opacity var(--fluent-fast) var(--fluent-ease);
}
html[data-site-sidebar="collapsed"] .site-sidebar {
    transform: translateX(-102%);
    opacity: 0;
    pointer-events: none;
}
.site-brand {
    flex: 0 0 auto;
    min-height: 76px;
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 14px 18px;
    color: var(--text-color);
    text-decoration: none;
    border-bottom: 1px solid var(--border-color);
    transition: background-color var(--fluent-fast) var(--fluent-ease), border-color var(--fluent-fast) var(--fluent-ease);
}
.site-brand:hover { text-decoration: none; color: var(--text-color); }
.site-brand-mark {
    width: 42px;
    height: 42px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex: 0 0 auto;
    border-radius: 11px;
    color: #fff;
    background-color: var(--secondary-color);
    box-shadow: 0 5px 14px rgba(52, 152, 219, 0.28);
    font-weight: 800;
    font-size: 1.25rem;
}
.site-brand-copy { min-width: 0; display: flex; flex-direction: column; line-height: 1.25; }
.site-brand-copy strong { font-size: 1.05rem; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.site-brand-copy small { color: var(--muted-color); margin-top: 3px; font-size: .72rem; letter-spacing: .04em; }
.site-sidebar-scroll {
    flex: 1 1 auto;
    min-height: 0;
    overflow-y: auto;
    overscroll-behavior: contain;
    padding: 16px 12px 24px;
    scrollbar-width: thin;
}
.site-nav-home {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 9px 12px;
    margin-bottom: 18px;
    border-radius: 8px;
    color: var(--text-color);
    text-decoration: none;
    font-weight: 600;
    border: 1px solid transparent;
    background-image: none;
    background-size: 180% 100%;
    background-position: 0 0;
    transition: color var(--fluent-fast) var(--fluent-ease), background-position var(--fluent-normal) var(--fluent-ease), border-color var(--fluent-fast) var(--fluent-ease);
}
.site-nav-home:hover { color: var(--primary-color); background-position: 100% 0; border-color: rgba(52, 152, 219, .16); text-decoration: none; }
.site-nav-home[aria-current="page"] { color: var(--primary-color); background: var(--site-soft-blue); border-color: rgba(52, 152, 219, .16); }
.site-nav-group { margin: 0 0 22px; }
.site-nav-group h2 {
    margin: 0 0 8px;
    padding: 0 12px;
    color: var(--text-color);
    font-size: .78rem;
    letter-spacing: .08em;
    text-transform: uppercase;
}
.site-nav-link {
    display: block;
    padding: 7px 12px;
    margin: 2px 0;
    border-left: 2px solid transparent;
    border-radius: 7px;
    color: var(--muted-color);
    font-size: .86rem;
    line-height: 1.45;
    text-decoration: none;
    word-break: break-word;
    background-image: none;
    background-size: 180% 100%;
    background-position: 0 0;
    transition: color var(--fluent-fast) var(--fluent-ease), background-position var(--fluent-normal) var(--fluent-ease), border-color var(--fluent-fast) var(--fluent-ease);
}
.site-nav-link:hover { color: var(--primary-color); background-position: 100% 0; text-decoration: none; }
.site-nav-link[aria-current="page"] {
    color: var(--primary-color);
    background: var(--site-soft-blue);
    border-left-color: var(--primary-color);
    font-weight: 650;
}
.site-nav-section-label {
    padding: 9px 12px 3px;
    color: var(--text-color);
    font-size: .76rem;
    font-weight: 700;
    letter-spacing: .04em;
}
.site-nav-children { margin: 0 0 8px 12px; padding-left: 10px; border-left: 1px solid var(--border-color); }
.site-nav-children .site-nav-link { padding: 6px 10px; font-size: .81rem; }
.site-sidebar-footer { flex: 0 0 auto; padding: 12px 14px 16px; border-top: 1px solid var(--border-color); }
.site-sidebar-meta-row {
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
    gap: 6px;
    margin-bottom: 7px;
}
.site-sidebar-version {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin: 0 4px 6px;
    padding: 0 6px 8px;
    border-bottom: 1px solid var(--border-color);
    color: var(--muted-color);
    font-size: .7rem;
}
.site-sidebar-meta-row .site-sidebar-version {
    min-height: 30px;
    margin: 0;
    padding: 0 8px;
    border: 1px solid var(--theme-border-soft);
    border-radius: 4px;
    justify-content: space-between;
}
.site-source-button {
    min-height: 30px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 0 9px;
    border: 1px solid transparent;
    border-radius: 4px;
    color: var(--theme-text);
    background: var(--theme-selection);
    text-decoration: none;
    font-size: .76rem;
    font-weight: 600;
    line-height: 1.25;
    text-align: center;
    transition: border-color var(--fluent-fast) var(--fluent-ease), background-color var(--fluent-fast) var(--fluent-ease);
}
.site-source-button:hover { color: var(--theme-text); border-color: var(--theme-accent); background: var(--theme-selection); text-decoration: none; }
.site-source-button:active { background: var(--theme-control-pressed); }
.site-source-action { margin: 20px 0; }
.site-sidebar-version strong {
    padding: 2px 7px;
    border: 1px solid var(--border-color);
    border-radius: 999px;
    color: var(--fluent-selected-fg);
    background: var(--fluent-state-selected);
    font-size: .68rem;
    font-weight: 650;
}
.site-repo-link {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 10px;
    color: var(--muted-color);
    text-decoration: none;
    border-radius: 7px;
    font-size: .84rem;
    transition: color var(--fluent-fast) var(--fluent-ease), background-color var(--fluent-fast) var(--fluent-ease);
}
.site-repo-link:hover { color: var(--primary-color); background: var(--toc-active-bg); text-decoration: none; }
.site-resize-handle {
    position: absolute;
    top: 76px;
    right: -4px;
    bottom: 16px;
    width: 8px;
    cursor: col-resize;
    touch-action: none;
}
.site-resize-handle::after {
    content: "";
    position: absolute;
    top: 45%;
    right: 3px;
    width: 2px;
    height: 44px;
    border-radius: 99px;
    background: transparent;
    transition: background .18s ease;
}
.site-resize-handle:hover::after,
.site-resize-handle:focus-visible::after { background: var(--primary-color); }
.site-workspace {
    min-width: 0;
    min-height: 100vh;
    margin-left: var(--site-sidebar-width);
    transition: margin-left var(--fluent-normal) var(--fluent-ease);
}
html[data-site-sidebar="collapsed"] .site-workspace { margin-left: 0; }
body.site-no-sidebar .site-workspace { margin-left: 0 !important; }
body.site-no-sidebar #siteNavToggle { display: none; }
body.site-no-topbar .site-topbar { display: none; }
body.site-no-search .site-search { display: none; }
body.site-no-theme .site-theme-button { display: none; }
body.site-no-footer .site-footer { display: none; }
body.site-no-backtop #siteBackTop { display: none; }
.site-topbar {
    position: sticky;
    top: 0;
    z-index: 260;
    min-height: var(--site-topbar-height);
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 20px;
    background: rgba(249, 249, 249, .93);
    border-bottom: 1px solid rgba(221, 221, 221, .75);
    backdrop-filter: blur(12px);
}
html[data-theme="dark"] .site-topbar {
    background: rgba(27, 38, 49, .93);
    border-bottom-color: rgba(74, 90, 104, .75);
}
.site-icon-button {
    width: 38px;
    height: 38px;
    flex: 0 0 auto;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border: 1px solid transparent;
    border-radius: 8px;
    background: transparent;
    color: var(--muted-color);
    cursor: pointer;
    font-size: 1.05rem;
    background-image: none;
    background-size: 220% 100%;
    background-position: 0 0;
    transition: color var(--fluent-fast) var(--fluent-ease), background-position var(--fluent-normal) var(--fluent-ease), border-color var(--fluent-fast) var(--fluent-ease), box-shadow var(--fluent-fast) var(--fluent-ease);
}
.site-icon-button:hover { color: var(--primary-color); background-position: 100% 0; border-color: rgba(52, 152, 219, .22); box-shadow: 0 2px 8px rgba(31, 101, 151, .10); }
.site-breadcrumb {
    min-width: 0;
    display: flex;
    align-items: center;
    gap: 8px;
    color: var(--muted-color);
    font-size: .86rem;
    white-space: nowrap;
}
.site-breadcrumb a { color: var(--text-color); text-decoration: none; font-weight: 600; }
.site-breadcrumb a:hover { color: var(--primary-color); }
.site-breadcrumb .site-current { overflow: hidden; text-overflow: ellipsis; }
.site-breadcrumb .site-sep { opacity: .45; }
.site-version {
    flex: 0 0 auto;
    padding: 2px 8px;
    border: 1px solid var(--border-color);
    border-radius: 6px;
    color: var(--muted-color);
    background: var(--panel-bg);
    font-size: .72rem;
}
.site-variant-selectors { display: flex; align-items: center; gap: 6px; flex: 0 0 auto; }
.site-locale-picker { position: relative; }
.site-locale-button {
    height: 34px;
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 0 8px;
    border: 1px solid transparent;
    border-radius: 8px;
    color: var(--text-color);
    background: transparent;
    cursor: pointer;
    font: inherit;
    font-size: .8rem;
    white-space: nowrap;
    transition: color var(--fluent-fast) var(--fluent-ease), background-color var(--fluent-fast) var(--fluent-ease), border-color var(--fluent-fast) var(--fluent-ease);
}
.site-locale-button:hover,
.site-locale-button[aria-expanded="true"] { background: var(--fluent-state-hover); border-color: var(--fluent-stroke-strong); }
.site-locale-button svg,
.site-locale-option svg {
    width: 20px;
    height: 14px;
    flex: 0 0 auto;
    border-radius: 2px;
    box-shadow: 0 0 0 1px rgba(40, 74, 98, .18);
}
.site-locale-button i { margin-left: 1px; color: var(--muted-color); font-style: normal; font-size: .68rem; }
.site-locale-menu {
    position: absolute;
    top: 42px;
    right: 0;
    z-index: 380;
    min-width: 190px;
    padding: 6px;
    border: 1px solid var(--border-color);
    border-radius: 11px;
    background: var(--site-acrylic-strong);
    box-shadow: 0 16px 40px rgba(0, 0, 0, .20);
    backdrop-filter: blur(20px) saturate(135%);
    animation: fluent-flyout-in var(--fluent-fast) var(--fluent-ease) both;
    transform-origin: top right;
}
.site-locale-menu[hidden] { display: none; }
.site-locale-option {
    width: 100%;
    display: grid;
    grid-template-columns: 20px 1fr 18px;
    align-items: center;
    gap: 9px;
    padding: 9px 10px;
    border: 0;
    border-radius: 7px;
    color: var(--text-color);
    background: transparent;
    cursor: pointer;
    text-align: left;
    font: inherit;
    font-size: .84rem;
    transition: color var(--fluent-fast) var(--fluent-ease), background-color var(--fluent-fast) var(--fluent-ease);
}
.site-locale-option:hover { background: var(--fluent-state-hover); }
.site-locale-option[aria-selected="true"] { color: var(--fluent-selected-fg); background: var(--fluent-state-selected); font-weight: 650; }
.site-locale-option b { color: var(--fluent-indicator); text-align: center; }
.site-variant-control { display: inline-flex; align-items: center; gap: 5px; color: var(--muted-color); font-size: .72rem; }
.site-variant-control select {
    height: 34px;
    max-width: 132px;
    padding: 0 24px 0 8px;
    border: 1px solid var(--border-color);
    border-radius: 8px;
    color: var(--text-color);
    background: var(--panel-bg);
    font: inherit;
    font-size: .8rem;
}
.site-search { position: relative; width: min(440px, 42vw); margin-left: auto; }
.site-search-input-wrap { position: relative; }
.site-search-icon {
    position: absolute;
    left: 12px;
    top: 0;
    bottom: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--muted-color);
    pointer-events: none;
}
.site-search-icon svg { width: 16px; height: 16px; display: block; }
.site-search input {
    width: 100%;
    height: 38px;
    padding: 0 62px 0 35px;
    border: 1px solid var(--border-color);
    border-radius: 10px;
    color: var(--text-color);
    background: var(--panel-bg);
    outline: none;
    font-size: .88rem;
}
.site-search input:focus { border-color: var(--primary-color); box-shadow: 0 0 0 3px rgba(52, 152, 219, .13); }
.site-search kbd {
    position: absolute;
    right: 8px;
    top: 50%;
    transform: translateY(-50%);
    padding: 1px 6px;
    border: 1px solid var(--border-color);
    border-radius: 5px;
    color: var(--muted-color);
    background: var(--site-soft-bg);
    font: .68rem/1.6 'Segoe UI', sans-serif;
    pointer-events: none;
}
.site-search-results {
    display: none;
    position: absolute;
    top: 46px;
    left: 0;
    right: 0;
    z-index: 360;
    max-height: min(68vh, 560px);
    overflow: auto;
    padding: 7px;
    background: var(--panel-bg);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    box-shadow: 0 18px 48px rgba(0, 0, 0, .22);
}
.site-search-results.open { display: block; }
.site-search-summary { padding: 7px 10px 9px; color: var(--muted-color); font-size: .75rem; }
.site-search-result {
    display: block;
    padding: 9px 10px;
    border-radius: 7px;
    color: inherit;
    text-decoration: none;
    border: 1px solid transparent;
}
.site-search-result:hover,
.site-search-result.active { background: var(--toc-active-bg); border-color: rgba(52, 152, 219, .12); text-decoration: none; }
.site-search-result strong { display: block; color: var(--primary-color); font-size: .89rem; }
.site-search-result small { display: block; color: var(--muted-color); font-size: .72rem; margin: 1px 0 3px; }
.site-search-result span { display: -webkit-box; overflow: hidden; color: var(--muted-color); font-size: .78rem; line-height: 1.45; -webkit-line-clamp: 2; -webkit-box-orient: vertical; }
.site-search-empty { padding: 18px 12px; color: var(--muted-color); text-align: center; font-size: .84rem; }
.site-theme-button { margin-left: 2px; }
.site-settings { position: relative; flex: 0 0 auto; }
.site-settings-panel {
    position: absolute;
    top: 46px;
    right: 0;
    z-index: 370;
    width: min(330px, calc(100vw - 24px));
    padding: 14px;
    background: var(--panel-bg);
    border: 1px solid var(--border-color);
    border-radius: 13px;
    box-shadow: 0 18px 48px rgba(0, 0, 0, .22);
}
.site-settings-panel[hidden] { display: none; }
.site-settings-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
.site-settings-head strong { color: var(--text-color); font-size: .94rem; }
.site-settings-close {
    width: 30px;
    height: 30px;
    border: 0;
    border-radius: 7px;
    color: var(--muted-color);
    background: transparent;
    cursor: pointer;
}
.site-settings-close:hover { color: var(--primary-color); background: var(--toc-active-bg); }
.site-setting-row {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 14px;
    padding: 10px 2px;
    border-top: 1px solid var(--border-color);
    cursor: pointer;
}
.site-setting-copy { min-width: 0; }
.site-setting-copy strong { display: block; color: var(--text-color); font-size: .86rem; }
.site-setting-copy small { display: block; margin-top: 2px; color: var(--muted-color); font-size: .73rem; line-height: 1.5; }
.site-setting-row input[type="checkbox"] {
    width: 18px;
    height: 18px;
    margin: 2px 0 0;
    accent-color: var(--primary-color);
    flex: 0 0 auto;
}
.site-settings-foot { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-top: 8px; padding-top: 10px; border-top: 1px solid var(--border-color); }
.site-settings-note { color: var(--muted-color); font-size: .7rem; }
.site-settings-reset { border: 0; background: none; color: var(--primary-color); cursor: pointer; font: inherit; font-size: .74rem; padding: 3px 0; white-space: nowrap; }
.site-settings-reset:hover { text-decoration: underline; }
.site-mobile-overlay { display: none; }
.site-main {
    padding: 14px 18px 0;
}
.site-sheet {
    width: min(1480px, 100%);
    min-height: calc(100vh - 98px);
    margin: 0 auto;
    background: var(--site-sheet-bg);
    border: 1px solid var(--border-color);
    border-radius: 18px;
    box-shadow: var(--site-shadow);
    overflow: clip;
    animation: fluent-surface-in var(--fluent-normal) var(--fluent-ease) both;
}
.site-doc-layout {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 188px;
    gap: clamp(26px, 3.6vw, 48px);
    align-items: start;
    padding: 50px clamp(26px, 4.5vw, 64px) 68px;
}
.site-doc-layout.no-toc { grid-template-columns: minmax(0, 1fr); }
.site-doc-layout.no-toc .site-doc-main { max-width: 980px; }
.site-doc-main { min-width: 0; max-width: 900px; }
.site-doc-header { padding-bottom: 26px; border-bottom: 1px solid var(--border-color); }
.site-doc-kicker {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 12px;
    color: var(--muted-color);
    font-size: .76rem;
    letter-spacing: .06em;
    text-transform: uppercase;
}
.site-doc-kicker .dot { width: 6px; height: 6px; border-radius: 50%; background: var(--primary-color); }
.site-doc-header h1 {
    margin: 0 0 12px;
    padding: 0;
    border: none;
    color: var(--primary-color);
    font-size: clamp(2rem, 4vw, 3rem);
    line-height: 1.18;
    letter-spacing: -.025em;
}
.site-doc-lead { max-width: 760px; margin: 0 0 20px; color: var(--muted-color); font-size: 1rem; text-align: left; }
.site-page-actions { display: flex; flex-wrap: wrap; gap: 8px; }
.site-action {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 7px 11px;
    border: 1px solid var(--border-color);
    border-radius: 8px;
    color: var(--primary-color);
    background: var(--panel-bg);
    cursor: pointer;
    text-decoration: none;
    font: inherit;
    font-size: .8rem;
    font-weight: 600;
    background-image: none;
    background-size: 200% 100%;
    background-position: 0 0;
    transition: color var(--fluent-fast) var(--fluent-ease), border-color var(--fluent-fast) var(--fluent-ease), background-position var(--fluent-normal) var(--fluent-ease), box-shadow var(--fluent-fast) var(--fluent-ease);
}
.site-action:hover { border-color: var(--primary-color); background-position: 100% 0; box-shadow: 0 2px 8px rgba(31, 101, 151, .10); text-decoration: none; }
.site-prose { padding-top: 12px; }
.site-prose > h1:first-child { display: none; }
.site-prose h2 { margin-top: 1.55em; }
.site-prose h3 { margin-top: 1.35em; }
.site-prose p { text-align: left; }
.site-prose li { margin: 7px 0; }
.site-prose a { color: var(--primary-color); }
.site-prose .code-container { border: 1px solid var(--border-color); box-shadow: 0 3px 12px rgba(0, 0, 0, .07); }
.site-prose .reading-aid { margin-top: 0; }
.site-toc {
    position: sticky;
    top: 92px;
    max-height: calc(100vh - 118px);
    overflow-y: auto;
    padding: 4px 2px 14px;
    font-size: .82rem;
    scrollbar-width: thin;
    transition: width var(--fluent-normal) var(--fluent-ease), padding var(--fluent-normal) var(--fluent-ease);
}
.site-toc-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 8px;
    padding-bottom: 8px;
    border-bottom: 1px solid var(--border-color);
}
.site-toc-title {
    margin: 0;
    padding: 0;
    color: var(--muted-color);
    font-size: .72rem;
    font-weight: 700;
    letter-spacing: .08em;
    text-transform: uppercase;
}
.site-toc-collapse {
    width: 28px;
    height: 28px;
    flex: 0 0 auto;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border: 1px solid transparent;
    border-radius: 7px;
    color: var(--muted-color);
    background: transparent;
    cursor: pointer;
    transition: color var(--fluent-fast) var(--fluent-ease), background-color var(--fluent-fast) var(--fluent-ease), border-color var(--fluent-fast) var(--fluent-ease);
}
.site-toc-collapse:hover { color: var(--fluent-selected-fg); background: var(--fluent-state-hover); border-color: var(--fluent-stroke-strong); }
.site-toc-collapse span { transition: transform var(--fluent-fast) var(--fluent-ease); }
body.site-toc-collapsed .site-doc-layout:not(.no-toc) { grid-template-columns: minmax(0, 1fr) 38px; }
body.site-toc-collapsed .site-toc { width: 38px; padding-inline: 4px; overflow: hidden; }
body.site-toc-collapsed .site-toc-title,
body.site-toc-collapsed .site-toc-body { display: none; }
body.site-toc-collapsed .site-toc-head { justify-content: center; border-bottom-color: transparent; }
body.site-toc-collapsed .site-toc-collapse { background: var(--fluent-state-selected); color: var(--fluent-selected-fg); }
body.site-toc-collapsed .site-toc-collapse span { transform: rotate(180deg); }
.site-toc .toc-list a { padding: 5px 8px; border-radius: 6px; border-left: 2px solid transparent; }
.site-toc .toc-list a.active { border-left-color: var(--primary-color); }
.site-toc .toc-sublist { margin-left: 4px; padding-left: 8px; }
.site-page-nav {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
    margin: 56px 0 8px;
}
.site-page-nav a {
    display: block;
    padding: 14px 16px;
    border: 1px solid var(--border-color);
    border-radius: 10px;
    color: inherit;
    text-decoration: none;
    background: var(--panel-bg);
    background-image: none;
    background-size: 220% 100%;
    background-position: 0 0;
    transition: border-color var(--fluent-fast) var(--fluent-ease), background-position var(--fluent-normal) var(--fluent-ease), box-shadow var(--fluent-fast) var(--fluent-ease), color var(--fluent-fast) var(--fluent-ease);
}
.site-page-nav a:hover { border-color: var(--primary-color); background-position: 100% 0; box-shadow: 0 6px 18px rgba(31, 101, 151, .12); transform: none; text-decoration: none; }
.site-page-nav .next { text-align: right; }
.site-page-nav small { display: block; color: var(--muted-color); font-size: .72rem; }
.site-page-nav strong { display: block; margin-top: 3px; color: var(--primary-color); font-size: .94rem; }
.site-page-nav .next-only { grid-column: 2; }
.site-footer {
    width: min(1480px, 100%);
    margin: 0 auto;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 12px 8px 16px;
    color: var(--muted-color);
    font-size: .74rem;
}
.site-raw-source { display: none; }
body.site-body .reading-aid { display: none; }
body.site-body.site-show-reading-aid .reading-aid { display: block; }
body.site-code-wrap .highlight,
body.site-code-wrap .highlight pre,
body.site-code-wrap .site-prose pre {
    white-space: pre-wrap;
    word-break: break-word;
    overflow-x: hidden;
}
html[data-site-motion="off"] { scroll-behavior: auto; }
html[data-site-motion="off"] .site-sidebar,
html[data-site-motion="off"] .site-workspace,
html[data-site-motion="off"] .site-back-top,
html[data-site-motion="off"] .site-path-card,
html[data-site-motion="off"] .site-mobile-overlay { transition: none !important; }
html[data-site-motion="off"] .site-body,
html[data-site-motion="off"] .site-body * { animation: none !important; transition: none !important; scroll-behavior: auto !important; }
.site-back-top {
    position: fixed;
    right: 24px;
    bottom: 24px;
    z-index: 240;
    width: 42px;
    height: 42px;
    border: 1px solid var(--border-color);
    border-radius: 50%;
    color: #fff;
    background: var(--primary-color);
    box-shadow: 0 5px 18px rgba(0, 0, 0, .22);
    cursor: pointer;
    opacity: 0;
    visibility: hidden;
    transform: translateY(8px);
    transition: opacity .2s ease, transform .2s ease, visibility .2s;
}
.site-back-top.show { opacity: 1; visibility: visible; transform: translateY(0); }

/* ---------- 站点首页 ---------- */
.site-home-hero {
    display: grid;
    grid-template-columns: minmax(0, 1.04fr) minmax(360px, .96fr);
    gap: clamp(38px, 6vw, 84px);
    align-items: center;
    padding: clamp(46px, 7vw, 84px) clamp(30px, 6vw, 86px) 54px;
}
.site-home-hero.no-sample { grid-template-columns: minmax(0, 1fr); }
.site-home-hero.no-sample .site-home-copy { max-width: 920px; }
.site-home-markdown { max-width: 980px; padding: clamp(34px, 6vw, 68px) clamp(28px, 7vw, 88px); }
.site-home-eyebrow {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 18px;
    color: var(--muted-color);
    font-size: .78rem;
    font-weight: 650;
    letter-spacing: .09em;
    text-transform: uppercase;
}
.site-home-eyebrow::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: var(--primary-color); box-shadow: 0 0 0 4px var(--site-soft-blue); }
.site-home-hero h1 {
    margin: 0;
    padding: 0;
    border: none;
    color: var(--primary-color);
    font-size: clamp(2.55rem, 5vw, 5rem);
    line-height: 1.08;
    letter-spacing: -.045em;
}
.site-home-description {
    max-width: 620px;
    margin: 24px 0 28px;
    color: var(--muted-color);
    font-size: clamp(1rem, 1.5vw, 1.13rem);
    line-height: 1.8;
    text-align: left;
}
.site-home-actions { display: flex; flex-wrap: wrap; align-items: center; gap: 12px 18px; }
.site-primary-button,
.site-quiet-link {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    text-decoration: none;
    font-weight: 650;
}
.site-primary-button {
    padding: 11px 20px;
    border-radius: 9px;
    color: #fff;
    background-image: none;
    background-size: 190% 100%;
    background-position: 0 0;
    box-shadow: 0 5px 14px rgba(41, 128, 185, .22);
    transition: background-position 240ms var(--fluent-ease), box-shadow var(--fluent-normal) var(--fluent-ease), filter var(--fluent-fast) var(--fluent-ease);
}
.site-primary-button:hover { color: #fff; background-position: 100% 0; box-shadow: 0 7px 20px rgba(41, 128, 185, .28); filter: saturate(1.08); text-decoration: none; transform: none; }
.site-quiet-link { color: var(--muted-color); transition: color var(--fluent-fast) var(--fluent-ease); }
.site-quiet-link:hover { color: var(--primary-color); text-decoration: none; }
.site-sample {
    min-width: 0;
    overflow: hidden;
    border: 1px solid var(--border-color);
    border-radius: 14px;
    background: var(--code-bg);
    box-shadow: 0 16px 38px rgba(34, 78, 108, .12);
}
.site-sample-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 10px 15px;
    border-bottom: 1px solid var(--border-color);
    color: var(--muted-color);
    background: var(--panel-bg);
    font: .72rem 'Fira Code', Consolas, monospace;
}
.site-sample-dots { display: inline-flex; gap: 5px; }
.site-sample-dots i { width: 7px; height: 7px; border-radius: 50%; background: var(--border-color); }
.site-sample-dots i:first-child { background: var(--primary-color); }
.site-sample .code-container { margin: 0; border-radius: 0; box-shadow: none; }
.site-sample .code-header { background: transparent; border-bottom: 1px solid var(--border-color); }
.site-sample pre { border-left: none; }
.site-sample-note {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 11px 15px;
    border-top: 1px solid var(--border-color);
    background: var(--panel-bg);
    color: var(--muted-color);
    font-size: .78rem;
}
.site-sample-note a { color: var(--primary-color); text-decoration: none; font-weight: 650; }
.site-home-section { padding: 32px clamp(30px, 6vw, 86px) 38px; border-top: 1px solid var(--border-color); }
.site-home-section-head { display: flex; align-items: baseline; justify-content: space-between; gap: 16px; margin-bottom: 18px; }
.site-home-section-head h2 { margin: 0; color: var(--text-color); font-size: 1.05rem; }
.site-home-section-head span { color: var(--muted-color); font-size: .78rem; }
.site-path-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); gap: 16px; }
.site-path-card {
    display: flex;
    flex-direction: column;
    min-height: 190px;
    padding: 18px;
    border: 1px solid var(--border-color);
    border-radius: 11px;
    color: inherit;
    background: var(--panel-bg);
    background-image: none;
    background-size: 220% 100%;
    background-position: 0 0;
    text-decoration: none;
    transition: background-position var(--fluent-normal) var(--fluent-ease), border-color var(--fluent-fast) var(--fluent-ease), box-shadow var(--fluent-fast) var(--fluent-ease);
}
.site-path-card:hover { border-color: var(--primary-color); background-position: 100% 0; box-shadow: 0 8px 22px rgba(31, 101, 151, .12); transform: none; text-decoration: none; }
.site-path-icon { color: var(--primary-color); font: 700 .82rem 'Fira Code', Consolas, monospace; }
.site-path-card h3 { margin: 10px 0 6px; color: var(--primary-color); font-size: 1.02rem; }
.site-path-card h3 a { color: inherit; text-decoration: none; }
.site-path-card p { margin: 0 0 14px; color: var(--muted-color); font-size: .84rem; line-height: 1.65; text-align: left; }
.site-path-links { display: flex; flex-wrap: wrap; gap: 6px 12px; margin-top: auto; }
.site-path-links a { color: var(--primary-color); font-size: .78rem; text-decoration: none; }
.site-path-links a:hover { text-decoration: underline; }
.site-home-links { display: flex; flex-wrap: wrap; gap: 12px; }
.site-home-link {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 9px 13px;
    border: 1px solid var(--border-color);
    border-radius: 8px;
    color: var(--text-color);
    background: var(--panel-bg);
    text-decoration: none;
    font-size: .84rem;
    font-weight: 600;
    background-image: none;
    background-size: 220% 100%;
    background-position: 0 0;
    transition: color var(--fluent-fast) var(--fluent-ease), border-color var(--fluent-fast) var(--fluent-ease), background-position var(--fluent-normal) var(--fluent-ease), box-shadow var(--fluent-fast) var(--fluent-ease);
}
.site-home-link:hover { color: var(--primary-color); border-color: var(--primary-color); background-position: 100% 0; box-shadow: 0 3px 10px rgba(31, 101, 151, .10); text-decoration: none; }
.site-home-link small { color: var(--muted-color); font-weight: 500; }

@keyframes fluent-surface-in {
    from { opacity: 0; filter: blur(2px); transform: scale(.995); }
    to { opacity: 1; filter: blur(0); transform: scale(1); }
}
@keyframes fluent-flyout-in {
    from { opacity: 0; transform: translateY(-4px) scale(.985); }
    to { opacity: 1; transform: translateY(0) scale(1); }
}
.site-settings-panel:not([hidden]),
.site-search-results.open {
    animation: fluent-flyout-in var(--fluent-fast) var(--fluent-ease) both;
    transform-origin: top right;
}
.site-settings-close,
.site-settings-reset,
.site-path-links a,
.site-prose a,
.site-breadcrumb a {
    transition: color var(--fluent-fast) var(--fluent-ease), background-color var(--fluent-fast) var(--fluent-ease), opacity var(--fluent-fast) var(--fluent-ease);
}
.site-settings-close:hover { background-color: var(--toc-active-bg); }
.site-body img { transition: opacity var(--fluent-normal) var(--fluent-ease), box-shadow var(--fluent-normal) var(--fluent-ease); }
.site-body img:hover { transform: none; box-shadow: 0 7px 18px rgba(0, 0, 0, .14); }
.site-prose img { cursor: zoom-in; }
body.site-lightbox-open { overflow: hidden; }
.site-image-lightbox {
    position: fixed;
    inset: 0;
    width: 100vw;
    height: 100vh;
    max-width: none;
    max-height: none;
    margin: 0;
    padding: 0;
    border: 0;
    color: var(--theme-text);
    background: transparent;
    overflow: hidden;
}
.site-image-lightbox::backdrop {
    background: rgba(15, 23, 32, .74);
    backdrop-filter: blur(8px) saturate(120%);
}
html[data-theme="dark"] .site-image-lightbox::backdrop { background: rgba(0, 0, 0, .82); }
.site-image-lightbox-surface { position: relative; width: 100%; height: 100%; }
.site-image-lightbox-stage {
    position: absolute;
    inset: 54px 72px 84px;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    border-radius: 8px;
    cursor: zoom-in;
    touch-action: none;
}
.site-image-lightbox-stage.zoomed { cursor: grab; }
.site-image-lightbox-stage.dragging { cursor: grabbing; }
.site-image-lightbox-image {
    display: block;
    width: auto;
    height: auto;
    max-width: 100%;
    max-height: 100%;
    margin: 0;
    border: 1px solid rgba(255, 255, 255, .18);
    border-radius: 4px;
    background: var(--theme-surface);
    box-shadow: 0 18px 60px rgba(0, 0, 0, .42);
    transform-origin: center center;
    user-select: none;
    -webkit-user-drag: none;
    transition: transform 120ms var(--fluent-ease);
}
.site-image-lightbox-stage.dragging .site-image-lightbox-image { transition: none; }
.site-body .site-image-lightbox-image:hover { transform: none; box-shadow: 0 18px 60px rgba(0, 0, 0, .42); }
.site-image-lightbox-button {
    width: 36px;
    height: 36px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex: 0 0 auto;
    border: 1px solid var(--theme-border);
    border-radius: 4px;
    color: var(--theme-text);
    background: var(--site-acrylic-strong);
    cursor: pointer;
    font: 600 1rem/1 'Segoe UI', sans-serif;
    transition: background-color var(--fluent-fast) var(--fluent-ease), border-color var(--fluent-fast) var(--fluent-ease), color var(--fluent-fast) var(--fluent-ease);
}
.site-image-lightbox-button:hover { color: var(--theme-accent); background: var(--theme-control-hover); border-color: var(--theme-accent); }
.site-image-lightbox-button:active { background: var(--theme-control-pressed); }
.site-image-lightbox-button:disabled { opacity: .35; cursor: default; pointer-events: none; }
.site-image-lightbox-close { position: absolute; top: 14px; right: 16px; z-index: 3; }
.site-image-lightbox-prev { position: absolute; left: 16px; top: 50%; z-index: 3; transform: translateY(-50%); }
.site-image-lightbox-next { position: absolute; right: 16px; top: 50%; z-index: 3; transform: translateY(-50%); }
.site-image-lightbox-bar {
    position: absolute;
    left: 50%;
    bottom: 16px;
    z-index: 3;
    max-width: calc(100vw - 28px);
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 6px 8px;
    border: 1px solid var(--theme-border);
    border-radius: 8px;
    background: var(--site-acrylic-strong);
    box-shadow: 0 8px 26px rgba(0, 0, 0, .28);
    backdrop-filter: blur(18px) saturate(135%);
    transform: translateX(-50%);
}
.site-image-lightbox-caption {
    max-width: min(42vw, 520px);
    margin: 0 4px;
    overflow: hidden;
    color: var(--theme-text-secondary);
    font-size: .78rem;
    text-overflow: ellipsis;
    white-space: nowrap;
}
.site-image-lightbox-counter { min-width: 44px; color: var(--theme-text-secondary); font-size: .76rem; text-align: center; font-variant-numeric: tabular-nums; }
.site-image-lightbox-zoom { display: inline-flex; align-items: center; gap: 4px; }
.site-image-lightbox-scale { min-width: 44px; color: var(--theme-text-secondary); font-size: .72rem; text-align: center; font-variant-numeric: tabular-nums; }
@media (max-width: 720px) {
    .site-image-lightbox-stage { inset: 50px 8px 86px; }
    .site-image-lightbox-prev { left: 4px; }
    .site-image-lightbox-next { right: 4px; }
    .site-image-lightbox-caption { display: none; }
    .site-image-lightbox-bar { gap: 4px; padding: 5px 6px; }
}
.site-body .copy-btn { border-radius: 7px; transition: background-color var(--fluent-fast) var(--fluent-ease), box-shadow var(--fluent-fast) var(--fluent-ease), filter var(--fluent-fast) var(--fluent-ease); }
.site-body .copy-btn.hover,
.site-body .copy-btn:hover { transform: none; }
.site-body .chapter-card,
.site-body .chapter-nav a,
.site-body .feature-item { transition: border-color var(--fluent-fast) var(--fluent-ease), box-shadow var(--fluent-fast) var(--fluent-ease), background-color var(--fluent-fast) var(--fluent-ease); }
.site-body a:focus-visible,
.site-body button:focus-visible,
.site-body input:focus-visible,
.site-body select:focus-visible,
.site-body [tabindex]:focus-visible {
    outline: 2px solid var(--primary-color);
    outline-offset: 2px;
}

/* Fluent solid-state tokens: controls, selections, and cards stay flat. */
.site-brand-mark,
.site-nav-home,
.site-nav-link,
.site-icon-button,
.site-action,
.site-page-nav a,
.site-primary-button,
.site-path-card,
.site-home-link {
    background-image: none !important;
    background-size: auto !important;
    background-position: 0 0 !important;
}
.site-brand-mark { background-color: var(--theme-accent); box-shadow: 0 2px 6px rgba(0, 0, 0, .14); }
.site-topbar { background: var(--site-acrylic-strong); border-bottom-color: var(--theme-divider); }
.site-sidebar { background: var(--site-acrylic-strong); border-right-color: var(--theme-divider); }
.site-nav-home:hover,
.site-nav-link:hover,
.site-toc .toc-list a:hover,
.site-search-result:hover,
.site-search-result.active { color: var(--fluent-selected-fg); background-color: var(--fluent-state-hover); }
.site-nav-home[aria-current="page"],
.site-nav-link[aria-current="page"],
.site-toc .toc-list a.active {
    color: var(--fluent-selected-fg);
    background-color: var(--fluent-state-selected);
    border-left-color: var(--fluent-indicator) !important;
    box-shadow: inset 3px 0 0 var(--fluent-indicator);
}
.site-nav-home[aria-current="page"] { border-color: transparent; }
.site-icon-button:hover { color: var(--fluent-selected-fg); background-color: var(--fluent-state-hover); border-color: var(--fluent-stroke-strong); box-shadow: none; }
.site-icon-button:active { background-color: var(--fluent-state-pressed); }
.site-action { background-color: var(--panel-bg); }
.site-action:hover { background-color: var(--fluent-state-hover); border-color: var(--fluent-indicator); box-shadow: none; }
.site-action:active { background-color: var(--fluent-state-pressed); }
.site-primary-button { background-color: var(--secondary-color); box-shadow: 0 3px 10px rgba(41, 128, 185, .22); filter: none; }
.site-primary-button:hover { background-color: var(--fluent-accent-hover); box-shadow: 0 4px 13px rgba(41, 128, 185, .26); filter: none; }
.site-primary-button:active { background-color: var(--fluent-accent-pressed); box-shadow: none; }
.site-path-card { background-color: var(--panel-bg); }
.site-path-card:hover,
.site-page-nav a:hover,
.site-home-link:hover { background-color: var(--fluent-state-hover); border-color: var(--fluent-indicator); box-shadow: none; }
.site-page-nav a.prev:hover { box-shadow: inset 3px 0 0 var(--fluent-indicator); }
.site-page-nav a.next:hover { box-shadow: inset -3px 0 0 var(--fluent-indicator); }
.site-home-link:active,
.site-path-card:active,
.site-page-nav a:active { background-color: var(--fluent-state-pressed); }
.site-settings-panel,
.site-search-results { background: var(--site-acrylic-strong); backdrop-filter: blur(20px) saturate(135%); }

/* ZufyUI ListView: 28px rows, 4px button corners, Selection fill, 3px capsule indicator. */
.site-nav-home,
.site-nav-link,
.site-locale-option,
.site-search-result,
.site-toc .toc-list a {
    position: relative;
    border-radius: 4px;
    transition: color var(--fluent-fast) var(--fluent-ease), background-color var(--fluent-fast) var(--fluent-ease);
}
.site-nav-home,
.site-nav-link {
    min-height: 28px;
    padding-top: 4px;
    padding-bottom: 4px;
    border-left-width: 0;
    border-radius: 4px;
    color: var(--theme-text-secondary);
}
.site-nav-link:hover,
.site-nav-home:hover,
.site-toc .toc-list a:hover { color: var(--theme-text); background: var(--theme-control-hover); }
.site-nav-link:active,
.site-nav-home:active,
.site-toc .toc-list a:active,
.site-locale-option:active,
.site-search-result:active { background: var(--theme-control-pressed); }
.site-nav-home[aria-current="page"],
.site-nav-link[aria-current="page"],
.site-toc .toc-list a.active,
.site-locale-option[aria-selected="true"],
.site-search-result.active {
    color: var(--theme-text);
    background: var(--theme-selection);
    border-left-width: 0 !important;
    box-shadow: none;
    font-weight: 600;
}
.site-toc-indicator {
    position: absolute;
    left: 0;
    top: 0;
    z-index: 3;
    width: 3px;
    height: 0;
    border-radius: 999px;
    background: var(--theme-accent);
    opacity: 0;
    pointer-events: none;
}
body.site-toc-collapsed .site-toc-indicator { display: none; }
.site-search-results { position: absolute; }
.site-search-list-indicator {
    position: absolute;
    left: 0;
    z-index: 2;
    width: 3px;
    height: 0;
    border-radius: 999px;
    background: var(--theme-accent);
    opacity: 0;
    pointer-events: none;
    transition: opacity 60ms linear;
}
.site-sidebar-scroll > nav { position: relative; }
.site-nav-indicator {
    position: absolute;
    left: 0;
    top: 0;
    z-index: 3;
    width: 3px;
    height: 0;
    border-radius: 999px;
    background: var(--theme-accent);
    opacity: 0;
    pointer-events: none;
    transition: opacity 60ms linear;
}
.site-toc .toc-list a {
    min-height: 28px;
    padding: 5px 8px 5px 10px;
    border-left-width: 0;
}
.site-search-result,
.site-locale-option { border-radius: 4px; }
.site-locale-option[aria-selected="true"] b { color: var(--theme-accent); }
.site-locale-option:hover,
.site-search-result:hover { color: var(--theme-text); background: var(--theme-control-hover); }
.site-toc .toc-caret,
.site-toc .toc-caret-space { width: 22px; height: 22px; }

/* ZufyUI TextBox: 30px, SurfaceAlt -> Surface on hover, 1px Border -> Accent, 2.5px bottom indicator. */
.site-search input {
    height: 30px;
    border: 1px solid var(--theme-border);
    border-radius: 4px;
    color: var(--theme-text);
    background: var(--theme-surface-alt);
    font-size: .82rem;
    transition: background-color var(--fluent-fast) var(--fluent-ease), border-color var(--fluent-fast) var(--fluent-ease), box-shadow var(--fluent-fast) var(--fluent-ease);
}
.site-search input::placeholder { color: var(--theme-text-disabled); opacity: 1; }
.site-search input:hover { background: var(--theme-surface); border-color: var(--theme-accent); }
.site-search input:focus {
    background: var(--theme-surface);
    border-color: var(--theme-accent);
    box-shadow: inset 0 -2.5px 0 var(--theme-accent);
}
.site-search-input-wrap:focus-within .site-search-icon { color: var(--theme-accent); }
.site-search kbd {
    border-color: var(--theme-divider);
    color: var(--theme-text-secondary);
    background: var(--theme-surface);
}

/* ZufyUI ComboBox/Button/Card defaults. */
.site-locale-button,
.site-variant-control select {
    height: 30px;
    border: 1px solid var(--theme-border);
    border-radius: 4px;
    color: var(--theme-text);
    background: var(--theme-control);
    transition: background-color var(--fluent-fast) var(--fluent-ease), border-color var(--fluent-fast) var(--fluent-ease);
}
.site-locale-button:hover,
.site-locale-button[aria-expanded="true"],
.site-variant-control select:hover { background: var(--theme-control-hover); border-color: var(--theme-accent); }
.site-locale-button:active { background: var(--theme-control-pressed); }
.site-primary-button { min-height: 36px; padding: 0 16px; border-radius: 4px; background: var(--theme-accent); }
.site-primary-button:hover { background: var(--theme-accent-hover); }
.site-primary-button:active { background: var(--theme-accent-pressed); }
.site-action { min-height: 30px; border-radius: 4px; color: var(--theme-text); background: var(--theme-surface-alt); border-color: var(--theme-border); }
.site-action:hover { background: var(--theme-surface); border-color: var(--theme-accent); }
.site-icon-button { border-radius: 4px; }
.site-path-card,
.site-page-nav a,
.site-home-link { border-radius: 8px; border-color: var(--theme-border); background-color: var(--theme-surface); }
.site-path-card:hover,
.site-page-nav a:hover { background-color: var(--theme-surface); border-color: var(--theme-accent); box-shadow: 0 1px 2px rgba(0, 0, 0, .08); }
.site-sheet { border-color: var(--theme-divider); border-radius: 8px; }
.site-sidebar-scroll,
.site-toc,
.site-search-results { scrollbar-color: var(--theme-scroll-thumb) var(--theme-scroll-track); }

/* Source-accurate hover/focus interpolation for TextBox and ListView surfaces. */
.site-sheet,
.site-path-card,
.site-page-nav a,
.site-home-link,
.site-action,
.site-locale-button,
.site-variant-control select,
.site-search input {
    border-color: var(--theme-border-control);
}
.site-sheet { border-color: var(--theme-border-soft); }
.site-nav-link[aria-current="page"],
.site-nav-home[aria-current="page"],
.site-toc .toc-list a.active,
.site-locale-option[aria-selected="true"],
.site-search-result.active {
    font-weight: 500;
}
.site-search-input-wrap { height: 30px; }
.site-search-input-wrap::after {
    content: "";
    position: absolute;
    inset: 0;
    z-index: 1;
    border: 0;
    border-radius: 4px;
    background: none;
    box-shadow: inset 0 0 0 2.5px var(--theme-accent);
    clip-path: inset(calc(100% - 2.5px) 0 0 0);
    pointer-events: none;
}
.site-search input {
    border-color: var(--theme-border-control);
    background: var(--theme-surface-alt);
    box-shadow: none;
}
.site-search input:hover {
    border-color: var(--theme-input-hover-border);
    background: var(--theme-surface);
    box-shadow: none;
}
.site-search input:focus,
.site-search input:focus-visible {
    outline: none !important;
    border-color: var(--theme-input-hover-border);
    background: var(--theme-surface);
    box-shadow: none;
}
.site-search-icon { left: 10px; color: var(--theme-text-secondary); }
.site-search-icon svg { width: 15px; height: 15px; }
.site-search kbd { border-color: var(--theme-border-soft); }
.site-action:hover,
.site-locale-button:hover,
.site-locale-button[aria-expanded="true"],
.site-variant-control select:hover {
    border-color: var(--theme-border);
}
.site-action:hover,
.site-path-card:hover,
.site-page-nav a:hover,
.site-home-link:hover { border-color: var(--theme-input-hover-border); }
.site-locale-button:hover,
.site-locale-button[aria-expanded="true"],
.site-variant-control select:hover { background: var(--theme-control-hover); }
.site-locale-button:active,
.site-variant-control select:active { background: var(--theme-control-pressed); }
.site-locale-menu {
    top: 30px;
    right: auto;
    left: 0;
    min-width: 160px;
    width: max-content;
    max-width: 360px;
    padding: 0;
    border-color: var(--theme-border);
    border-radius: 4px;
    background: var(--theme-surface);
    box-shadow: 0 4px 12px rgba(0, 0, 0, .18);
    animation-duration: 140ms;
}
.site-locale-option {
    min-height: 24px;
    height: 24px;
    grid-template-columns: 20px 1fr;
    padding: 0 8px;
    border-radius: 0;
    color: var(--theme-text);
    background: transparent;
}
.site-locale-option:hover,
.site-search-result:hover { color: var(--theme-text); background: var(--theme-control-hover); }
.site-locale-option[aria-selected="true"],
.site-locale-option[aria-selected="true"]:hover { color: var(--theme-text); background: var(--theme-selection); font-weight: 400; }
.site-locale-option[aria-selected="true"]::before {
    content: "";
    position: absolute;
    left: 0;
    top: 20%;
    width: 3px;
    height: 60%;
    border-radius: 999px;
    background: var(--theme-accent);
}
.site-search-result.active:hover { color: var(--theme-text); background: var(--theme-selection); }
.site-icon-button { border-color: transparent; }
.site-icon-button:hover { border-color: var(--theme-border-control); background: var(--theme-control-hover); }
.site-setting-row input[type="checkbox"] {
    position: relative;
    width: 16px;
    height: 16px;
    margin-top: 1px;
    padding: 0;
    display: inline-block;
    appearance: none;
    -webkit-appearance: none;
    border: 1.4px solid var(--theme-border);
    border-radius: 4px;
    background: transparent;
    accent-color: auto;
    cursor: pointer;
    transition: background-color 111ms linear, border-color 111ms linear;
}
.site-setting-row:hover input[type="checkbox"]:not(:checked) { background: rgba(0, 120, 214, .15); }
.site-setting-row input[type="checkbox"]:checked {
    border-color: transparent;
    background: var(--theme-accent);
}
.site-setting-row input[type="checkbox"]::after {
    content: "";
    position: absolute;
    inset: -1.4px;
    background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpolyline points='4.16 8.32 6.88 11.52 12.16 4.8' fill='none' stroke='%23fff' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E") center / 16px 16px no-repeat;
    clip-path: inset(0 100% 0 0);
    pointer-events: none;
    transition: clip-path 56ms linear;
}
.site-setting-row input[type="checkbox"]:checked::after {
    clip-path: inset(0 0 0 0);
    transition-delay: 55ms;
}
.site-path-card,
.site-page-nav a {
    border-color: var(--theme-border);
    border-radius: 8px;
    background: var(--theme-surface-raised);
    box-shadow: 0 1px 2px rgba(0, 0, 0, .08);
    transition: background-color 100ms var(--fluent-ease), border-color 100ms var(--fluent-ease), box-shadow 100ms var(--fluent-ease);
}
.site-path-card:hover,
.site-page-nav a:hover {
    background: var(--theme-control-hover);
    border-color: rgba(0, 120, 214, .55);
    box-shadow: 0 1px 2px rgba(0, 0, 0, .08);
}
html[data-theme="dark"] .site-path-card:hover,
html[data-theme="dark"] .site-page-nav a:hover { border-color: rgba(76, 194, 255, .55); }
.site-path-card:active,
.site-page-nav a:active { background: var(--theme-control-pressed); }
.site-primary-button,
.site-action {
    min-height: 36px;
    padding: 0 12px;
    border-radius: 4px;
    font-size: 16px;
    font-weight: 400;
    transition: background-color 100ms var(--fluent-ease), border-color 100ms var(--fluent-ease), color 100ms var(--fluent-ease);
}
.site-primary-button {
    border: 0;
    color: var(--theme-text-on-accent);
    background: var(--theme-accent);
}
.site-primary-button:hover { color: var(--theme-text-on-accent); background: var(--theme-accent-hover); }
.site-primary-button:active { background: var(--theme-accent-pressed); }
.site-action {
    color: var(--theme-text);
    background: var(--theme-control);
    border: 1px solid var(--theme-border);
}
.site-action:hover { color: var(--theme-text); background: var(--theme-control-hover); border-color: var(--theme-accent); }
.site-action:active { background: var(--theme-control-pressed); }
.site-sidebar .site-nav-home,
.site-sidebar .site-nav-link { transition: color 100ms linear, background-color 0ms linear; }
.site-action {
    border: 0;
    background: var(--theme-control);
    transition: background-color 100ms cubic-bezier(.215, .61, .355, 1);
}
.site-action:hover { background: var(--theme-control-hover); border: 0; box-shadow: none; }
.site-action:active { background: var(--theme-control-pressed); }
.site-locale-button,
.site-variant-control select { transition: background-color 80ms cubic-bezier(.1, .9, .2, 1), border-color 80ms cubic-bezier(.1, .9, .2, 1); }
.site-locale-button i {
    display: inline-block;
    transition: transform 110ms cubic-bezier(.1, .9, .2, 1);
}
.site-locale-button[aria-expanded="true"] i { transform: rotate(180deg); }
.site-locale-option { transition: background-color 80ms cubic-bezier(.1, .9, .2, 1), color 80ms cubic-bezier(.1, .9, .2, 1); }
@keyframes combo-list-expand {
    from { clip-path: inset(0 0 100% 0); opacity: .25; }
    to { clip-path: inset(0 0 0 0); opacity: 1; }
}
.site-locale-menu {
    overflow: hidden;
    animation-name: combo-list-expand;
    animation-duration: 110ms;
    animation-timing-function: cubic-bezier(.1, .9, .2, 1);
    animation-fill-mode: both;
    transform-origin: top center;
}
.site-primary-button { transition: background-color 100ms cubic-bezier(.215, .61, .355, 1); }
.site-locale-menu.closing {
    animation-direction: reverse;
    pointer-events: none;
}
.site-main { padding: var(--ui-main-padding-top) var(--ui-main-padding-x) 0; }
.site-sheet {
    max-width: var(--ui-sheet-max-width);
    min-height: calc(100vh - var(--site-topbar-height) - var(--ui-sheet-min-height-offset));
}
.site-doc-layout {
    grid-template-columns: minmax(0, 1fr) var(--ui-toc-width);
    gap: var(--ui-doc-column-gap);
    padding: var(--ui-doc-padding-top) var(--ui-doc-padding-inline) var(--ui-doc-padding-bottom);
}
.site-doc-layout.no-toc { grid-template-columns: minmax(0, 1fr); }
.site-doc-main,
.site-doc-layout.no-toc .site-doc-main { max-width: var(--ui-doc-main-max-width); }
body.site-toc-collapsed .site-doc-layout:not(.no-toc) {
    grid-template-columns: minmax(0, 1fr) var(--ui-toc-collapsed-width);
}
body.site-toc-collapsed .site-toc { width: var(--ui-toc-collapsed-width); }
.site-home-hero {
    padding: var(--ui-home-hero-padding-top) var(--ui-home-padding-inline) var(--ui-home-hero-padding-bottom);
}
.site-home-section {
    padding: var(--ui-home-section-padding-top) var(--ui-home-padding-inline) var(--ui-home-section-padding-bottom);
}
.site-body { font-family: 'Segoe UI', 'Microsoft YaHei UI', 'Microsoft YaHei', sans-serif; font-size: 14px; }

@media (max-width: 1000px) {
    .site-sidebar {
        width: min(330px, 88vw);
        transform: translateX(-103%);
        opacity: 0;
        pointer-events: none;
        box-shadow: 18px 0 50px rgba(0, 0, 0, .2);
    }
    body.site-mobile-nav .site-sidebar { transform: translateX(0); opacity: 1; pointer-events: auto; }
    .site-resize-handle { display: none; }
    .site-workspace,
    html[data-site-sidebar="collapsed"] .site-workspace { margin-left: 0; }
    .site-mobile-overlay {
        position: fixed;
        inset: 0;
        z-index: 300;
        display: block;
        background: rgba(15, 26, 36, .42);
        opacity: 0;
        visibility: hidden;
        transition: opacity .2s ease, visibility .2s;
    }
    body.site-mobile-nav .site-mobile-overlay { opacity: 1; visibility: visible; }
    .site-search { width: min(390px, 46vw); }
    .site-doc-layout { grid-template-columns: minmax(0, 1fr); padding: 38px clamp(24px, 5vw, 52px) 54px; }
    body.site-toc-collapsed .site-doc-layout:not(.no-toc) { grid-template-columns: minmax(0, 1fr); }
    .site-doc-main { max-width: 900px; }
    .site-toc { display: none; }
    .site-home-hero { grid-template-columns: 1fr; }
    .site-sample { max-width: 780px; }
}
@media (max-width: 720px) {
    .site-topbar { gap: 5px; padding: 9px 10px; }
    .site-breadcrumb > :not(.site-current):not(:last-child) { display: none; }
    .site-breadcrumb .site-sep { display: none; }
    .site-version { display: none; }
    .site-variant-selectors { gap: 3px; }
    .site-variant-control > span { display: none; }
    .site-locale-button span { display: none; }
    .site-locale-menu { position: absolute; top: 30px; left: auto; right: 0; }
    .site-variant-control select { max-width: 88px; padding-left: 5px; }
    .site-search { width: auto; flex: 1 1 auto; margin-left: 0; }
    .site-search kbd { display: none; }
    .site-search input { padding-right: 10px; }
    .site-search-results { position: fixed; top: 58px; left: 10px; right: 10px; width: auto; }
    .site-settings-panel { position: fixed; top: 58px; right: 10px; }
    .site-main { padding: 8px 8px 0; }
    .site-sheet { min-height: calc(100vh - 76px); border-radius: 13px; }
    .site-doc-layout { padding: 28px 20px 44px; }
    .site-doc-header h1 { font-size: 2.15rem; }
    .site-page-nav { grid-template-columns: 1fr; }
    .site-page-nav .next-only { grid-column: auto; }
    .site-home-hero { padding: 38px 22px 36px; gap: 34px; }
    .site-home-hero h1 { font-size: clamp(2.35rem, 13vw, 3.5rem); }
    .site-home-section { padding: 26px 22px 30px; }
    .site-path-grid { grid-template-columns: 1fr; }
    .site-footer { padding-inline: 14px; flex-direction: column; align-items: flex-start; }
    .site-back-top { right: 14px; bottom: 14px; }
    .site-sample-note { align-items: flex-start; flex-direction: column; }
    .site-sample .highlight { overflow-x: auto; }
}
@media (prefers-reduced-motion: reduce) {
    html { scroll-behavior: auto; }
    .site-sidebar, .site-workspace, .site-back-top, .site-mobile-overlay { transition: none; }
}
'''

SITE_JS = r'''
(function () {
    var root = document.documentElement;
    var body = document.body;
    var siteUi = window.ZUFYDOCS_UI || {
        layout: { sidebarWidth: 268, sidebarMinWidth: 220, sidebarMaxWidth: 360 }
    };

    // -------- 主题 --------
    var themeBtn = document.getElementById('siteThemeToggle');
    var savedTheme = null;
    try { savedTheme = localStorage.getItem('zufydocs-theme'); } catch (e) {}
    var prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
    var initialTheme = root.getAttribute('data-theme');
    var theme = savedTheme || ((initialTheme && initialTheme !== 'auto') ? initialTheme : (prefersDark ? 'dark' : 'light'));
    function applyTheme(value) {
        root.setAttribute('data-theme', value);
        if (themeBtn) {
            themeBtn.textContent = value === 'dark' ? '\u2600' : '\u263D';
            themeBtn.setAttribute('aria-label', '__SITE_THEME_TITLE__');
        }
    }
    applyTheme(theme);
    if (themeBtn) themeBtn.addEventListener('click', function () {
        theme = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
        try { localStorage.setItem('zufydocs-theme', theme); } catch (e) {}
        applyTheme(theme);
    });

    // -------- 站点设置：阅读辅助、代码换行、动效 --------
    var settingsDefaults = { readingAid: false, codeWrap: false, motion: true };
    var defaultsNode = document.getElementById('siteSettingsDefaults');
    if (defaultsNode) {
        try { settingsDefaults = JSON.parse(defaultsNode.textContent); } catch (e) {}
    }
    var siteSettings = {};
    Object.keys(settingsDefaults).forEach(function (key) { siteSettings[key] = settingsDefaults[key]; });
    try {
        var savedSettings = JSON.parse(localStorage.getItem('zufydocs-site-settings') || 'null');
        if (savedSettings && typeof savedSettings === 'object') {
            Object.keys(siteSettings).forEach(function (key) {
                if (typeof savedSettings[key] === 'boolean') siteSettings[key] = savedSettings[key];
            });
        }
    } catch (e) {}
    var settingsToggle = document.getElementById('siteSettingsToggle');
    var settingsPanel = document.getElementById('siteSettingsPanel');
    var settingsClose = document.getElementById('siteSettingsClose');
    var settingsReset = document.getElementById('siteSettingsReset');
    var settingInputs = Array.prototype.slice.call(document.querySelectorAll('[data-site-setting]'));
    function saveSettings() {
        try { localStorage.setItem('zufydocs-site-settings', JSON.stringify(siteSettings)); } catch (e) {}
    }
    function applySiteSettings() {
        body.classList.toggle('site-show-reading-aid', siteSettings.readingAid === true);
        body.classList.toggle('site-code-wrap', siteSettings.codeWrap === true);
        root.setAttribute('data-site-motion', siteSettings.motion === false ? 'off' : 'on');
        settingInputs.forEach(function (input) {
            input.checked = siteSettings[input.getAttribute('data-site-setting')] === true;
        });
    }
    function setSettingsPanel(open) {
        if (!settingsPanel || !settingsToggle) return;
        settingsPanel.hidden = !open;
        settingsToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
        if (open) {
            var first = settingsPanel.querySelector('input, button');
            if (first) first.focus();
        }
    }
    settingInputs.forEach(function (input) {
        input.addEventListener('change', function () {
            siteSettings[input.getAttribute('data-site-setting')] = input.checked;
            saveSettings();
            applySiteSettings();
        });
    });
    if (settingsToggle) settingsToggle.addEventListener('click', function (event) {
        event.stopPropagation();
        setSettingsPanel(settingsPanel ? settingsPanel.hidden : false);
    });
    if (settingsClose) settingsClose.addEventListener('click', function () { setSettingsPanel(false); });
    if (settingsReset) settingsReset.addEventListener('click', function () {
        siteSettings = {};
        Object.keys(settingsDefaults).forEach(function (key) { siteSettings[key] = settingsDefaults[key]; });
        try { localStorage.removeItem('zufydocs-site-settings'); } catch (e) {}
        applySiteSettings();
    });
    document.addEventListener('click', function (event) {
        if (settingsPanel && !settingsPanel.hidden && !settingsPanel.contains(event.target) &&
            (!settingsToggle || !settingsToggle.contains(event.target))) {
            setSettingsPanel(false);
        }
    });
    applySiteSettings();

    // -------- 语言选择：国旗菜单与本地偏好 --------
    var localePicker = document.getElementById('siteLocalePicker');
    var localeButton = document.getElementById('siteLocaleButton');
    var localeMenu = document.getElementById('siteLocaleMenu');
    var localeCloseTimer = null;
    function setLocaleMenu(open) {
        if (!localeButton || !localeMenu) return;
        localeButton.setAttribute('aria-expanded', open ? 'true' : 'false');
        if (open) {
            clearTimeout(localeCloseTimer);
            localeMenu.hidden = false;
            localeMenu.classList.remove('closing');
            var option = localeMenu.querySelector('.site-locale-option');
            if (option) option.focus();
        } else if (!localeMenu.hidden) {
            localeMenu.classList.add('closing');
            localeCloseTimer = setTimeout(function () {
                localeMenu.hidden = true;
                localeMenu.classList.remove('closing');
            }, 110);
        }
    }
    if (localeButton && localeMenu) {
        localeButton.addEventListener('click', function (event) {
            event.stopPropagation();
            setLocaleMenu(localeMenu.hidden || localeMenu.classList.contains('closing'));
        });
        localeMenu.querySelectorAll('.site-locale-option').forEach(function (option) {
            option.addEventListener('click', function () {
                try { localStorage.setItem('zufydocs-site-locale', option.getAttribute('data-locale')); } catch (e) {}
                window.location.href = option.getAttribute('data-href');
            });
        });
        document.addEventListener('click', function (event) {
            if (!localePicker.contains(event.target)) setLocaleMenu(false);
        });
    }

    // -------- 侧栏：桌面折叠、移动抽屉、拖拽调宽 --------
    var desktopQuery = window.matchMedia('(min-width: 1001px)');
    var navToggle = document.getElementById('siteNavToggle');
    var navOverlay = document.getElementById('siteMobileOverlay');
    var resizeHandle = document.getElementById('siteResizeHandle');
    var sidebarState = { collapsed: root.getAttribute('data-site-sidebar') === 'collapsed', width: siteUi.layout.sidebarWidth };
    try {
        var storedSidebar = JSON.parse(localStorage.getItem('zufydocs-site-sidebar') || 'null');
        if (storedSidebar) {
            sidebarState.collapsed = storedSidebar.collapsed === true;
            if (Number.isFinite(storedSidebar.width)) sidebarState.width = Math.min(siteUi.layout.sidebarMaxWidth, Math.max(siteUi.layout.sidebarMinWidth, storedSidebar.width));
        }
    } catch (e) {}
    function saveSidebar() {
        try { localStorage.setItem('zufydocs-site-sidebar', JSON.stringify(sidebarState)); } catch (e) {}
    }
    function applySidebar() {
        var collapsed = desktopQuery.matches && sidebarState.collapsed;
        root.setAttribute('data-site-sidebar', collapsed ? 'collapsed' : 'expanded');
        root.style.setProperty('--site-sidebar-width', sidebarState.width + 'px');
        if (!desktopQuery.matches) {
            collapsed = false;
            root.setAttribute('data-site-sidebar', 'expanded');
        }
        if (navToggle) {
            var expanded = desktopQuery.matches ? !collapsed : body.classList.contains('site-mobile-nav');
            navToggle.setAttribute('aria-expanded', expanded ? 'true' : 'false');
            navToggle.setAttribute('aria-label', desktopQuery.matches
                ? (collapsed ? '__SITE_EXPAND_NAV__' : '__SITE_COLLAPSE_NAV__')
                : (body.classList.contains('site-mobile-nav') ? '__SITE_CLOSE_NAV__' : '__SITE_OPEN_NAV__'));
        }
    }
    if (navToggle) navToggle.addEventListener('click', function () {
        if (desktopQuery.matches) {
            sidebarState.collapsed = !sidebarState.collapsed;
            saveSidebar();
        } else {
            body.classList.toggle('site-mobile-nav');
        }
        applySidebar();
    });
    if (navOverlay) navOverlay.addEventListener('click', function () {
        body.classList.remove('site-mobile-nav');
        applySidebar();
    });
    if (resizeHandle) {
        resizeHandle.addEventListener('pointerdown', function (event) {
            if (!desktopQuery.matches) return;
            event.preventDefault();
            var startX = event.clientX;
            var startWidth = sidebarState.width;
            resizeHandle.setPointerCapture(event.pointerId);
            function move(moveEvent) {
                sidebarState.width = Math.min(siteUi.layout.sidebarMaxWidth, Math.max(siteUi.layout.sidebarMinWidth, startWidth + moveEvent.clientX - startX));
                root.style.setProperty('--site-sidebar-width', sidebarState.width + 'px');
            }
            function finish() {
                resizeHandle.removeEventListener('pointermove', move);
                resizeHandle.removeEventListener('pointerup', finish);
                resizeHandle.removeEventListener('pointercancel', finish);
                saveSidebar();
            }
            resizeHandle.addEventListener('pointermove', move);
            resizeHandle.addEventListener('pointerup', finish);
            resizeHandle.addEventListener('pointercancel', finish);
        });
        resizeHandle.addEventListener('keydown', function (event) {
            if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
            event.preventDefault();
            sidebarState.width = Math.min(siteUi.layout.sidebarMaxWidth, Math.max(siteUi.layout.sidebarMinWidth, sidebarState.width + (event.key === 'ArrowRight' ? 12 : -12)));
            root.style.setProperty('--site-sidebar-width', sidebarState.width + 'px');
            resizeHandle.setAttribute('aria-valuenow', String(sidebarState.width));
            saveSidebar();
        });
    }
    function handleViewportChange() {
        if (desktopQuery.matches) body.classList.remove('site-mobile-nav');
        applySidebar();
    }
    applySidebar();
    if (desktopQuery.addEventListener) desktopQuery.addEventListener('change', handleViewportChange);
    else if (desktopQuery.addListener) desktopQuery.addListener(handleViewportChange);

    // -------- 列表指示器：按 ListView 的指示器位置切换逻辑移动 --------
    var navIndicator = document.getElementById('siteNavIndicator');
    var navScroller = document.querySelector('.site-sidebar-scroll');
    var navLinks = Array.prototype.slice.call(document.querySelectorAll('.site-sidebar .site-nav-home, .site-sidebar .site-nav-link'));
    function saveNavScroll() {
        if (!navScroller) return;
        try { sessionStorage.setItem('zufydocs-nav-scroll', String(navScroller.scrollTop)); } catch (e) {}
    }
    if (navScroller) {
        var savedNavScroll = NaN;
        try { savedNavScroll = Number(sessionStorage.getItem('zufydocs-nav-scroll')); } catch (e) {}
        if (Number.isFinite(savedNavScroll) && savedNavScroll >= 0) {
            navScroller.scrollTop = savedNavScroll;
            requestAnimationFrame(function () { navScroller.scrollTop = savedNavScroll; });
        }
        navScroller.addEventListener('scroll', saveNavScroll, { passive: true });
    }
    function navIndicatorGeometry(link) {
        if (!link) return null;
        return {
            top: link.offsetTop + link.offsetHeight * 0.2,
            left: link.offsetLeft,
            height: link.offsetHeight * 0.6
        };
    }
    function animateListIndicator(element, targetTop, animate) {
        if (!element) return;
        if (element._indicatorFrame) cancelAnimationFrame(element._indicatorFrame);
        var motion = element._indicatorMotion || { top: targetTop, last: 0 };
        if (!animate) {
            motion.top = targetTop;
            element.style.top = targetTop + 'px';
            element._indicatorMotion = motion;
            return;
        }
        motion.last = performance.now();
        function step(now) {
            var dt = Math.min(0.1, Math.max(0, (now - motion.last) / 1000));
            motion.last = now;
            var factor = 1 - Math.exp(-dt * 18);
            motion.top += (targetTop - motion.top) * factor;
            if (Math.abs(targetTop - motion.top) < 0.01) motion.top = targetTop;
            element.style.top = motion.top + 'px';
            if (Math.abs(targetTop - motion.top) >= 0.01) {
                element._indicatorFrame = requestAnimationFrame(step);
            }
        }
        element._indicatorMotion = motion;
        element._indicatorFrame = requestAnimationFrame(step);
    }
    function placeNavIndicator(geometry, animate) {
        if (!navIndicator || !geometry) return;
        navIndicator.style.left = geometry.left + 'px';
        navIndicator.style.height = geometry.height + 'px';
        navIndicator.style.opacity = '1';
        animateListIndicator(navIndicator, geometry.top, animate === true);
    }
    var activeNavLink = document.querySelector('.site-sidebar .site-nav-home[aria-current="page"], .site-sidebar .site-nav-link[aria-current="page"]');
    var currentNavGeometry = navIndicatorGeometry(activeNavLink);
    if (navIndicator && currentNavGeometry) {
        var previousNavGeometry = null;
        try { previousNavGeometry = JSON.parse(sessionStorage.getItem('zufydocs-nav-indicator') || 'null'); } catch (e) {}
        if (previousNavGeometry && Number.isFinite(previousNavGeometry.top)) {
            navIndicator.style.left = previousNavGeometry.left + 'px';
            navIndicator.style.height = previousNavGeometry.height + 'px';
            navIndicator.style.opacity = '1';
            animateListIndicator(navIndicator, previousNavGeometry.top, false);
            requestAnimationFrame(function () { placeNavIndicator(currentNavGeometry, true); });
        } else {
            placeNavIndicator(currentNavGeometry, false);
        }
        navLinks.forEach(function (link) {
            link.addEventListener('click', function () {
                var next = navIndicatorGeometry(link);
                if (next && link.hasAttribute('href')) {
                    try {
                        sessionStorage.setItem('zufydocs-nav-indicator', JSON.stringify(currentNavGeometry || next));
                        saveNavScroll();
                    } catch (e) {}
                }
            });
        });
    }

    // -------- 页内目录：折叠、滚动高亮与平滑跳转 --------
    var tocCollapse = document.getElementById('siteTocCollapse');
    var tocCollapsed = false;
    try { tocCollapsed = localStorage.getItem('zufydocs-site-toc-collapsed') === '1'; } catch (e) {}
    function applyTocCollapsed(value) {
        tocCollapsed = value === true;
        body.classList.toggle('site-toc-collapsed', tocCollapsed);
        if (tocCollapse) tocCollapse.setAttribute('aria-expanded', tocCollapsed ? 'false' : 'true');
        try { localStorage.setItem('zufydocs-site-toc-collapsed', tocCollapsed ? '1' : '0'); } catch (e) {}
    }
    applyTocCollapsed(tocCollapsed);
    if (tocCollapse) tocCollapse.addEventListener('click', function () {
        applyTocCollapsed(!tocCollapsed);
        requestAnimationFrame(refreshTocLayout);
    });
    var tocState = {};
    try { tocState = JSON.parse(localStorage.getItem('zufydocs-site-toc-state') || '{}'); } catch (e) { tocState = {}; }
    document.querySelectorAll('.site-toc .toc-caret[data-toc]').forEach(function (button) {
        var slug = button.getAttribute('data-toc');
        var item = button.closest('li');
        if (tocState[slug]) item.classList.add('collapsed');
        button.addEventListener('click', function (event) {
            event.preventDefault();
            event.stopPropagation();
            item.classList.toggle('collapsed');
            tocState[slug] = item.classList.contains('collapsed');
            try { localStorage.setItem('zufydocs-site-toc-state', JSON.stringify(tocState)); } catch (e) {}
            requestAnimationFrame(refreshTocLayout);
        });
    });
    var tocLinks = Array.prototype.slice.call(document.querySelectorAll('.site-toc .toc-list a[data-target]'));
    var tocTargets = tocLinks.map(function (link) { return document.getElementById(link.getAttribute('data-target')); });
    var tocScroller = document.getElementById('siteToc');
    var tocIndicator = document.getElementById('siteTocIndicator');
    var lastTocIndex = -2;
    function placeTocIndicator(link, animate) {
        if (!tocIndicator) return;
        if (!link) {
            tocIndicator.style.opacity = '0';
            return;
        }
        tocIndicator.style.left = link.offsetLeft + 'px';
        tocIndicator.style.height = (link.offsetHeight * 0.6) + 'px';
        tocIndicator.style.opacity = '1';
        animateListIndicator(tocIndicator, link.offsetTop + link.offsetHeight * 0.2, animate === true);
    }
    function refreshTocLayout() {
        spyToc();
        if (tocLinks[lastTocIndex]) placeTocIndicator(tocLinks[lastTocIndex], false);
    }
    function spyToc() {
        if (!tocLinks.length) return;
        var position = window.scrollY + 145;
        var current = -1;
        for (var i = 0; i < tocTargets.length; i++) {
            var target = tocTargets[i];
            if (target && target.offsetTop <= position) current = i;
        }
        if (current < 0) current = 0;
        tocLinks.forEach(function (link, index) { link.classList.toggle('active', index === current); });
        if (current !== lastTocIndex) {
            placeTocIndicator(tocLinks[current], lastTocIndex >= 0);
            lastTocIndex = current;
        }
        if (current >= 0 && tocScroller) {
            var active = tocLinks[current];
            var linkRect = active.getBoundingClientRect();
            var boxRect = tocScroller.getBoundingClientRect();
            if (linkRect.top < boxRect.top + 8 || linkRect.bottom > boxRect.bottom - 8) {
                tocScroller.scrollTop += linkRect.top - boxRect.top - tocScroller.clientHeight / 2 + linkRect.height / 2;
            }
        }
    }
    window.addEventListener('scroll', spyToc, { passive: true });
    window.addEventListener('resize', spyToc);
    spyToc();
    tocLinks.forEach(function (link) {
        link.addEventListener('click', function (event) {
            var target = document.getElementById(link.getAttribute('data-target'));
            if (!target) return;
            event.preventDefault();
            var top = target.getBoundingClientRect().top + window.scrollY - 86;
            window.scrollTo({ top: top, behavior: 'smooth' });
            if (history.replaceState) history.replaceState(null, '', '#' + link.getAttribute('data-target'));
        });
    });

    // -------- 阅读辅助 --------
    var readingToggle = document.getElementById('readingAidToggle');
    if (readingToggle) readingToggle.addEventListener('click', function () {
        readingToggle.closest('.reading-aid').classList.toggle('open');
    });

    // -------- 复制与返回顶部 --------
    function writeClipboard(text) {
        if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
        return new Promise(function (resolve, reject) {
            var area = document.createElement('textarea');
            area.value = text;
            area.style.position = 'fixed';
            area.style.opacity = '0';
            document.body.appendChild(area);
            area.select();
            try {
                if (document.execCommand('copy')) resolve();
                else reject(new Error('copy failed'));
            } catch (error) { reject(error); }
            document.body.removeChild(area);
        });
    }
    document.querySelectorAll('[data-copy-source]').forEach(function (button) {
        button.addEventListener('click', function () {
            var source = document.querySelector(button.getAttribute('data-copy-source'));
            if (!source) return;
            var oldLabel = button.textContent;
            writeClipboard(source.textContent).then(function () {
                button.textContent = '__SITE_COPIED__';
                setTimeout(function () { button.textContent = oldLabel; }, 1800);
            }).catch(function () {});
        });
    });
    var backTop = document.getElementById('siteBackTop');
    if (backTop) {
        window.addEventListener('scroll', function () { backTop.classList.toggle('show', window.scrollY > 420); }, { passive: true });
        backTop.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
    }

    // -------- 全站搜索：按需加载分片索引、字段权重、键盘选择 --------
    var search = document.getElementById('siteSearch');
    var searchInput = document.getElementById('siteSearchInput');
    var searchResults = document.getElementById('siteSearchResults');
    var searchMetaUrl = window.ZUFYDOCS_SEARCH_META_URL || '';
    var searchItems = [];
    var searchIndexPromise = null;
    var searchIndexReady = false;
    var searchCachePrefix = 'zufydocs-search-v1:';
    var activeResult = -1;
    function closeSearch() {
        if (!searchResults || !search) return;
        searchResults.classList.remove('open');
        searchResults.innerHTML = '';
        activeResult = -1;
    }
    function snippet(text, query) {
        text = text || '';
        var lower = text.toLowerCase();
        var at = lower.indexOf(query);
        if (at < 0) return text.slice(0, 170) + (text.length > 170 ? '…' : '');
        var start = Math.max(0, at - 55);
        var end = Math.min(text.length, at + query.length + 120);
        return (start > 0 ? '…' : '') + text.slice(start, end) + (end < text.length ? '…' : '');
    }
    function resultHref(item) {
        var route = item.route || '';
        var anchor = item.anchor ? '#' + encodeURIComponent(item.anchor) : '';
        return (body.getAttribute('data-root') || '') + route + 'index.html' + anchor;
    }
    function loadScript(src) {
        return new Promise(function (resolve, reject) {
            var script = document.createElement('script');
            script.src = src;
            script.onload = resolve;
            script.onerror = function () { reject(new Error('search resource failed')); };
            document.head.appendChild(script);
        });
    }
    function loadSearchIndex() {
        if (searchIndexPromise) return searchIndexPromise;
        if (!searchMetaUrl) return Promise.reject(new Error('search index is not configured'));
        searchIndexPromise = loadScript(searchMetaUrl).then(function () {
            var meta = window.ZUFYDOCS_SEARCH_META || { shards: [] };
            var rootPrefix = body.getAttribute('data-root') || '';
            var shardPaths = meta.shards || [];
            var version = meta.version || shardPaths.join('|');
            var cacheBase = searchCachePrefix + version + ':';
            var cached = {};
            var missing = [];
            shardPaths.forEach(function (path) {
                try {
                    var raw = localStorage.getItem(cacheBase + path);
                    var parsed = raw ? JSON.parse(raw) : null;
                    if (Array.isArray(parsed)) cached[path] = parsed;
                    else missing.push(path);
                } catch (e) {
                    missing.push(path);
                }
            });
            window.ZUFYDOCS_SEARCH_SHARDS = [];
            return Promise.all(missing.map(function (path) {
                return loadScript(rootPrefix + path);
            })).then(function () {
                window.ZUFYDOCS_SEARCH_SHARDS = window.ZUFYDOCS_SEARCH_SHARDS || [];
                var loaded = {};
                window.ZUFYDOCS_SEARCH_SHARDS.forEach(function (entry) {
                    if (entry && entry.path && Array.isArray(entry.items)) {
                        loaded[entry.path] = entry.items;
                        try {
                            localStorage.setItem(cacheBase + entry.path, JSON.stringify(entry.items));
                        } catch (e) {}
                    }
                });
                searchItems = [];
                shardPaths.forEach(function (path) {
                    var items = loaded[path] || cached[path] || [];
                    searchItems = searchItems.concat(items);
                });
                try {
                    var stale = [];
                    for (var i = 0; i < localStorage.length; i++) {
                        var key = localStorage.key(i);
                        if (key && key.indexOf(searchCachePrefix) === 0 && key.indexOf(cacheBase) !== 0) stale.push(key);
                    }
                    stale.forEach(function (key) { localStorage.removeItem(key); });
                } catch (e) {}
                searchIndexReady = true;
            });
        }).catch(function (error) {
            searchIndexPromise = null;
            searchIndexReady = false;
            throw error;
        });
        return searchIndexPromise;
    }
    function fieldScore(value, query, weight, prefixWeight, prefixEnabled) {
        var text = (value || '').toLowerCase();
        if (!text || !query) return 0;
        if (text === query) return weight * 2.2;
        var at = text.indexOf(query);
        if (at < 0) return 0;
        if (at === 0 || text.indexOf(' ' + query) >= 0) return weight + (prefixEnabled ? prefixWeight : 0);
        return weight;
    }
    function moveSearchListIndicator(row) {
        if (!searchResults) return;
        var indicator = searchResults.querySelector('.site-search-list-indicator');
        if (!indicator) {
            indicator = document.createElement('div');
            indicator.className = 'site-search-list-indicator';
            indicator.setAttribute('aria-hidden', 'true');
            searchResults.appendChild(indicator);
        }
        if (!row) {
            indicator.style.opacity = '0';
            return;
        }
        var targetTop = row.offsetTop + row.offsetHeight * 0.2;
        var shouldAnimate = indicator.style.opacity === '1' && !!indicator._indicatorMotion;
        indicator.style.height = (row.offsetHeight * 0.6) + 'px';
        indicator.style.left = '0px';
        indicator.style.opacity = '1';
        animateListIndicator(indicator, targetTop, shouldAnimate);
    }
    function setActiveResult(index) {
        var rows = searchResults.querySelectorAll('.site-search-result');
        if (!rows.length) return;
        activeResult = (index + rows.length) % rows.length;
        rows.forEach(function (row, i) { row.classList.toggle('active', i === activeResult); });
        moveSearchListIndicator(rows[activeResult]);
        rows[activeResult].scrollIntoView({ block: 'nearest' });
    }
    function renderSearch() {
        if (!searchInput || !searchResults) return;
        var rawQuery = searchInput.value.trim();
        var query = rawQuery.toLowerCase();
        searchResults.innerHTML = '';
        activeResult = -1;
        if (!searchIndexReady) {
            searchResults.innerHTML = '<div class="site-search-empty">__SITE_SEARCH_LOADING__</div>';
            searchResults.classList.add('open');
            loadSearchIndex().then(function () {
                renderSearch();
            }).catch(function () {
                searchResults.innerHTML = '<div class="site-search-empty">__SITE_SEARCH_FAILED__</div>';
                searchResults.classList.add('open');
            });
            return;
        }
        if (!query) {
            searchResults.innerHTML = '<div class="site-search-summary">__SITE_SEARCH_HINT__</div>';
            searchResults.classList.add('open');
            return;
        }
        var meta = window.ZUFYDOCS_SEARCH_META || {};
        var weights = meta.weights || {};
        var prefixEnabled = meta.prefix !== false;
        var scored = [];
        searchItems.forEach(function (item) {
            var score =
                fieldScore(item.title, query, weights.title || 8, weights.prefix || 3, prefixEnabled) +
                fieldScore(item.page, query, weights.page || 4, weights.prefix || 3, prefixEnabled) +
                fieldScore(item.group, query, weights.group || 2, weights.prefix || 3, prefixEnabled) +
                fieldScore(item.description, query, weights.description || 2, weights.prefix || 3, prefixEnabled) +
                fieldScore(item.text, query, weights.text || 1, weights.prefix || 3, prefixEnabled);
            if (score > 0) scored.push({ item: item, score: score });
        });
        scored.sort(function (a, b) { return b.score - a.score; });
        scored = scored.slice(0, 30);
        if (!scored.length) {
            searchResults.innerHTML = '<div class="site-search-empty">__SITE_SEARCH_EMPTY__</div>';
            searchResults.classList.add('open');
            return;
        }
        var summary = document.createElement('div');
        summary.className = 'site-search-summary';
        summary.textContent = scored.length + ' · ' + query;
        searchResults.appendChild(summary);
        scored.forEach(function (entry) {
            var item = entry.item;
            var link = document.createElement('a');
            link.className = 'site-search-result';
            link.href = resultHref(item);
            var title = document.createElement('strong');
            title.textContent = item.title || item.page || '';
            var meta = document.createElement('small');
            meta.textContent = [item.page, item.group].filter(Boolean).join(' · ');
            var copy = document.createElement('span');
            copy.textContent = snippet(item.text || item.description || '', query);
            link.appendChild(title);
            link.appendChild(meta);
            link.appendChild(copy);
            link.addEventListener('click', closeSearch);
            searchResults.appendChild(link);
        });
        searchResults.classList.add('open');
    }
    if (search && searchInput && searchResults) {
        searchInput.addEventListener('focus', renderSearch);
        searchInput.addEventListener('input', renderSearch);
        searchInput.addEventListener('keydown', function (event) {
            if (event.key === 'ArrowDown') { event.preventDefault(); setActiveResult(activeResult + 1); }
            else if (event.key === 'ArrowUp') { event.preventDefault(); setActiveResult(activeResult - 1); }
            else if (event.key === 'Enter' && activeResult >= 0) {
                var row = searchResults.querySelectorAll('.site-search-result')[activeResult];
                if (row) window.location.href = row.href;
            } else if (event.key === 'Escape') {
                searchInput.blur();
                closeSearch();
            }
        });
        document.addEventListener('click', function (event) {
            if (!search.contains(event.target)) closeSearch();
        });
    }
    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape' && localeMenu && !localeMenu.hidden) {
            setLocaleMenu(false);
            if (localeButton) localeButton.focus();
        }
        if (event.key === 'Escape' && settingsPanel && !settingsPanel.hidden) {
            setSettingsPanel(false);
            if (settingsToggle) settingsToggle.focus();
        }
        if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
            event.preventDefault();
            if (searchInput) { searchInput.focus(); searchInput.select(); }
        }
        if (event.key === 'Escape' && body.classList.contains('site-mobile-nav')) {
            body.classList.remove('site-mobile-nav');
            applySidebar();
        }
    });

    // -------- 正文图片预览：灯箱、缩放、拖拽与画廊切换 --------
    var imageGallery = Array.prototype.slice.call(document.querySelectorAll('.site-prose img')).filter(function (image) {
        return !image.hasAttribute('data-no-preview');
    });
    var imageLightbox = null;
    var lightboxStage, lightboxImage, lightboxCaption, lightboxCounter;
    var lightboxPrev, lightboxNext, lightboxClose, lightboxScale;
    var lightboxIndex = 0, lightboxZoom = 1, lightboxX = 0, lightboxY = 0;
    var lightboxTrigger = null, lightboxDrag = null, lightboxMoved = false, lightboxSuppressClick = false;
    function makeLightboxButton(label, className, text) {
        var button = document.createElement('button');
        button.type = 'button';
        button.className = 'site-image-lightbox-button ' + className;
        button.setAttribute('aria-label', label);
        button.title = label;
        button.textContent = text;
        return button;
    }
    function ensureImageLightbox() {
        if (imageLightbox) return;
        imageLightbox = document.createElement('dialog');
        imageLightbox.className = 'site-image-lightbox';
        imageLightbox.setAttribute('aria-label', '__IMAGE_PREVIEW__');
        var surface = document.createElement('div');
        surface.className = 'site-image-lightbox-surface';
        lightboxStage = document.createElement('div');
        lightboxStage.className = 'site-image-lightbox-stage';
        lightboxImage = document.createElement('img');
        lightboxImage.className = 'site-image-lightbox-image';
        lightboxImage.alt = '';
        lightboxImage.draggable = false;
        lightboxStage.appendChild(lightboxImage);
        lightboxClose = makeLightboxButton('__IMAGE_CLOSE__', 'site-image-lightbox-close', '\u2715');
        lightboxPrev = makeLightboxButton('__IMAGE_PREV__', 'site-image-lightbox-prev', '\u2039');
        lightboxNext = makeLightboxButton('__IMAGE_NEXT__', 'site-image-lightbox-next', '\u203a');
        var bar = document.createElement('div');
        bar.className = 'site-image-lightbox-bar';
        lightboxCounter = document.createElement('span');
        lightboxCounter.className = 'site-image-lightbox-counter';
        lightboxCaption = document.createElement('span');
        lightboxCaption.className = 'site-image-lightbox-caption';
        var zoom = document.createElement('span');
        zoom.className = 'site-image-lightbox-zoom';
        var zoomOut = makeLightboxButton('__IMAGE_ZOOM_OUT__', 'site-image-zoom-out', '\u2212');
        var scale = makeLightboxButton('__IMAGE_RESET__', 'site-image-zoom-reset', '1:1');
        lightboxScale = document.createElement('span');
        lightboxScale.className = 'site-image-lightbox-scale';
        var zoomIn = makeLightboxButton('__IMAGE_ZOOM_IN__', 'site-image-zoom-in', '+');
        zoom.appendChild(zoomOut); zoom.appendChild(scale); zoom.appendChild(lightboxScale); zoom.appendChild(zoomIn);
        bar.appendChild(lightboxCounter); bar.appendChild(lightboxCaption); bar.appendChild(zoom);
        surface.appendChild(lightboxStage); surface.appendChild(lightboxClose);
        surface.appendChild(lightboxPrev); surface.appendChild(lightboxNext); surface.appendChild(bar);
        imageLightbox.appendChild(surface);
        document.body.appendChild(imageLightbox);
        function setLightboxZoom(value) {
            lightboxZoom = Math.min(8, Math.max(0.25, value));
            if (lightboxZoom <= 1.001) { lightboxZoom = 1; lightboxX = 0; lightboxY = 0; }
            else {
                var maxX = lightboxImage.clientWidth * (lightboxZoom - 1) * 0.5;
                var maxY = lightboxImage.clientHeight * (lightboxZoom - 1) * 0.5;
                lightboxX = Math.min(maxX, Math.max(-maxX, lightboxX));
                lightboxY = Math.min(maxY, Math.max(-maxY, lightboxY));
            }
            lightboxImage.style.transform = 'translate3d(' + lightboxX + 'px,' + lightboxY + 'px,0) scale(' + lightboxZoom + ')';
            lightboxStage.classList.toggle('zoomed', lightboxZoom > 1.001);
            lightboxScale.textContent = Math.round(lightboxZoom * 100) + '%';
        }
        function showLightboxImage(index) {
            lightboxIndex = (index + imageGallery.length) % imageGallery.length;
            var source = imageGallery[lightboxIndex];
            lightboxImage.src = source.currentSrc || source.src;
            lightboxImage.alt = source.alt || '';
            lightboxCaption.textContent = source.alt || '';
            lightboxCaption.hidden = !source.alt;
            lightboxCounter.textContent = (lightboxIndex + 1) + ' / ' + imageGallery.length;
            lightboxPrev.disabled = lightboxNext.disabled = imageGallery.length < 2;
            lightboxZoom = 1; lightboxX = 0; lightboxY = 0; lightboxMoved = false;
            setLightboxZoom(1);
        }
        function closeLightbox() {
            if (!imageLightbox || !imageLightbox.open) return;
            if (imageLightbox.close) imageLightbox.close();
            else imageLightbox.removeAttribute('open');
        }
        lightboxClose.addEventListener('click', closeLightbox);
        lightboxPrev.addEventListener('click', function () { showLightboxImage(lightboxIndex - 1); });
        lightboxNext.addEventListener('click', function () { showLightboxImage(lightboxIndex + 1); });
        zoomOut.addEventListener('click', function () { setLightboxZoom(lightboxZoom / 1.25); });
        zoomIn.addEventListener('click', function () { setLightboxZoom(lightboxZoom * 1.25); });
        scale.addEventListener('click', function () { setLightboxZoom(1); });
        lightboxStage.addEventListener('click', function (event) {
            if (event.target === lightboxStage) closeLightbox();
        });
        lightboxImage.addEventListener('click', function () {
            if (lightboxMoved || lightboxSuppressClick) { lightboxMoved = false; lightboxSuppressClick = false; return; }
            setLightboxZoom(lightboxZoom > 1.001 ? 1 : 2);
        });
        lightboxStage.addEventListener('wheel', function (event) {
            event.preventDefault();
            setLightboxZoom(lightboxZoom * (event.deltaY < 0 ? 1.12 : 1 / 1.12));
        }, { passive: false });
        lightboxStage.addEventListener('pointerdown', function (event) {
            if (event.button !== 0) return;
            lightboxDrag = { id: event.pointerId, startX: event.clientX, startY: event.clientY, x: lightboxX, y: lightboxY };
            lightboxStage.setPointerCapture(event.pointerId);
            if (lightboxZoom > 1.001) lightboxStage.classList.add('dragging');
        });
        lightboxStage.addEventListener('pointermove', function (event) {
            if (!lightboxDrag || lightboxDrag.id !== event.pointerId) return;
            var dx = event.clientX - lightboxDrag.startX;
            var dy = event.clientY - lightboxDrag.startY;
            if (Math.abs(dx) + Math.abs(dy) > 4) lightboxMoved = true;
            if (lightboxZoom > 1.001) {
                lightboxX = lightboxDrag.x + dx;
                lightboxY = lightboxDrag.y + dy;
                setLightboxZoom(lightboxZoom);
            }
        });
        lightboxStage.addEventListener('pointerup', function (event) {
            if (!lightboxDrag || lightboxDrag.id !== event.pointerId) return;
            var dx = event.clientX - lightboxDrag.startX;
            lightboxDrag = null;
            lightboxStage.classList.remove('dragging');
            if (lightboxZoom <= 1.001 && Math.abs(dx) > 60 && imageGallery.length > 1) {
                lightboxSuppressClick = true;
                showLightboxImage(lightboxIndex + (dx < 0 ? 1 : -1));
            }
            setTimeout(function () { lightboxMoved = false; }, 0);
        });
        lightboxStage.addEventListener('pointercancel', function () {
            lightboxDrag = null;
            lightboxStage.classList.remove('dragging');
            setTimeout(function () { lightboxMoved = false; }, 0);
        });
        imageLightbox.addEventListener('close', function () {
            body.classList.remove('site-lightbox-open');
            lightboxStage.classList.remove('dragging');
            if (lightboxTrigger) lightboxTrigger.focus();
        });
        imageLightbox.addEventListener('cancel', function (event) {
            event.preventDefault();
            closeLightbox();
        });
        imageLightbox.addEventListener('keydown', function (event) {
            if (event.key === 'ArrowLeft' && imageGallery.length > 1) { event.preventDefault(); showLightboxImage(lightboxIndex - 1); }
            else if (event.key === 'ArrowRight' && imageGallery.length > 1) { event.preventDefault(); showLightboxImage(lightboxIndex + 1); }
            else if (event.key === '+' || event.key === '=') { event.preventDefault(); setLightboxZoom(lightboxZoom * 1.25); }
            else if (event.key === '-') { event.preventDefault(); setLightboxZoom(lightboxZoom / 1.25); }
            else if (event.key === '0') { event.preventDefault(); setLightboxZoom(1); }
        });
        imageLightbox._showImage = showLightboxImage;
    }
    function openImageLightbox(index, trigger) {
        ensureImageLightbox();
        lightboxTrigger = trigger;
        imageLightbox._showImage(index);
        body.classList.add('site-lightbox-open');
        if (imageLightbox.showModal) imageLightbox.showModal();
        else imageLightbox.setAttribute('open', '');
        lightboxClose.focus();
    }
    imageGallery.forEach(function (image, index) {
        image.tabIndex = 0;
        image.setAttribute('role', 'button');
        image.setAttribute('aria-label', '__IMAGE_PREVIEW__');
        image.addEventListener('click', function () { openImageLightbox(index, image); });
        image.addEventListener('keydown', function (event) {
            if (event.key === 'Enter' || event.key === ' ') {
                event.preventDefault();
                openImageLightbox(index, image);
            }
        });
    });
})();

function copyCode(id, button) {
    var code = document.getElementById(id);
    if (!code) return;
    var oldLabel = button.textContent;
    var text = code.textContent;
    function done() {
        button.classList.add('copied');
        button.textContent = '__SITE_COPIED__';
        setTimeout(function () {
            button.classList.remove('copied');
            button.textContent = oldLabel || '__SITE_COPY__';
        }, 1800);
    }
    if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(done).catch(function () {});
        return;
    }
    var area = document.createElement('textarea');
    area.value = text;
    area.style.position = 'fixed';
    area.style.opacity = '0';
    document.body.appendChild(area);
    area.select();
    try { if (document.execCommand('copy')) done(); } catch (error) {}
    document.body.removeChild(area);
}
function animateButton(button) { button.classList.add('hover'); }
function resetButton(button) { button.classList.remove('hover'); }
function animateFeature(item) { item.classList.add('hover'); }
function resetFeature(item) { item.classList.remove('hover'); }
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


def apply_vars_recursive(value, variables):
    if isinstance(value, str):
        return apply_vars(value, variables)
    if isinstance(value, list):
        return [apply_vars_recursive(item, variables) for item in value]
    if isinstance(value, dict):
        return {key: apply_vars_recursive(item, variables) for key, item in value.items()}
    return value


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
    global GENERATED_TRACKER
    if GENERATED_TRACKER is not None:
        GENERATED_TRACKER.add(os.path.abspath(path))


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


# ============================================================
#  通用多页文档站
# ============================================================
SITE_TEMPLATE = '''<!DOCTYPE html>
<html lang="__HTML_LANG__" data-theme="__THEME__" data-site-sidebar="expanded" data-site-motion="__SITE_MOTION__">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="__DESCRIPTION__">
    <title>__TITLE__</title>
__ICON__
__UI_CONFIG__
    <script>
        (function () {
            var root = document.documentElement;
            var ui = window.ZUFYDOCS_UI || { layout: { sidebarMinWidth: 220, sidebarMaxWidth: 360 } };
            try {
                var theme = localStorage.getItem('zufydocs-theme');
                if (theme === 'light' || theme === 'dark') root.dataset.theme = theme;
                else if (root.dataset.theme === 'auto') root.dataset.theme = matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
            } catch (e) {}
            try {
                var sidebar = JSON.parse(localStorage.getItem('zufydocs-site-sidebar') || 'null');
                if (sidebar) {
                    if (sidebar.collapsed === true) root.dataset.siteSidebar = 'collapsed';
                    if (Number.isFinite(sidebar.width)) root.style.setProperty('--site-sidebar-width', Math.min(ui.layout.sidebarMaxWidth, Math.max(ui.layout.sidebarMinWidth, sidebar.width)) + 'px');
                }
            } catch (e) {}
        })();
    </script>
__LOCALE_BOOT__
__STYLE_ASSETS__
</head>
<body class="site-body __BODY_CLASSES__" data-root="__ROOT__" data-route="__ROUTE__">
__SETTINGS_DEFAULTS__
    <div class="site-app">
__SIDEBAR__
        <div class="site-mobile-overlay" id="siteMobileOverlay"></div>
        <div class="site-workspace">
            <header class="site-topbar">
                <button class="site-icon-button" id="siteNavToggle" type="button" aria-controls="siteSidebar" aria-expanded="true" aria-label="__TOGGLE_NAV_LABEL__">&#9776;</button>
                <div class="site-breadcrumb">
__BREADCRUMB__
                </div>
                <div class="site-search" id="siteSearch">
                    <div class="site-search-input-wrap">
                        __SEARCH_ICON__
                        <input id="siteSearchInput" type="search" placeholder="__SEARCH_PLACEHOLDER__" autocomplete="off" spellcheck="false" aria-label="__SEARCH_PLACEHOLDER__">
                        <kbd>__SHORTCUT__</kbd>
                    </div>
                    <div class="site-search-results" id="siteSearchResults" role="listbox"></div>
                </div>
__VARIANT_SELECTORS__
                <button class="site-icon-button site-theme-button" id="siteThemeToggle" type="button" title="__THEME_TITLE__">&#9789;</button>
__SETTINGS_MARKUP__
            </header>
            <main class="site-main">
__CONTENT__
            </main>
            <footer class="site-footer">
                <span>__FOOTER__</span>
                <span>__BUILT__</span>
            </footer>
        </div>
    </div>
    <button class="site-back-top" id="siteBackTop" type="button" title="__BACK_TO_TOP__" aria-label="__BACK_TO_TOP__">&#8593;</button>
__RAW_SOURCE__
__SCRIPT_ASSETS__
</body>
</html>
'''


def normalize_site_route(route):
    route = str(route or '').strip().replace('\\', '/').strip('/')
    if not route:
        return ''
    parts = route.split('/')
    if any(not part or part in ('.', '..') or not re.match(r'^[\w.\-\u4e00-\u9fff]+$', part, re.UNICODE)
           for part in parts):
        raise ValueError("invalid site route: %s" % route)
    return '/'.join(parts) + '/'


def site_route_output(out_dir, route):
    parts = [part for part in route.strip('/').split('/') if part]
    return os.path.join(out_dir, *parts, 'index.html')


def site_relative_url(from_route, to_route, filename='index.html'):
    from_dir = from_route.strip('/') or '.'
    target = (to_route.strip('/') + '/' if to_route.strip('/') else '') + filename
    return posixpath.relpath(target, start=from_dir)


def site_root_prefix(route):
    depth = len([part for part in route.strip('/').split('/') if part])
    return '../' * depth


def is_external_url(value):
    value = str(value or '').strip()
    return not value or value.startswith(('#', '//')) or bool(re.match(r'^[a-zA-Z][a-zA-Z0-9+.\-]*:', value))


SITE_COMPONENT_DEFAULTS = {
    'sidebar': True,
    'topbar': True,
    'search': True,
    'theme': True,
    'settings': True,
    'variant_switcher': True,
    'toc': True,
    'reading_aid': True,
    'page_actions': True,
    'page_navigation': True,
    'footer': True,
    'back_to_top': True,
}

SITE_SETTINGS_DEFAULTS = {
    'reading_aid': False,
    'code_wrap': False,
    'motion': True,
}

SITE_UI_DEFAULTS = {
    'layout': {
        'sidebarWidth': 268,
        'sidebarMinWidth': 220,
        'sidebarMaxWidth': 360,
        'topbarHeight': 64,
        'sheetMaxWidth': 1480,
        'docMainMaxWidth': 900,
        'tocWidth': 188,
        'tocCollapsedWidth': 38,
    },
    'spacing': {
        'mainPaddingX': 18,
        'mainPaddingTop': 14,
        'sheetMinHeightOffset': 34,
        'docPaddingTop': 50,
        'docPaddingBottom': 68,
        'docPaddingInline': 64,
        'docColumnGap': 48,
        'homeHeroPaddingTop': 84,
        'homeHeroPaddingBottom': 54,
        'homePaddingInline': 86,
        'homeSectionPaddingTop': 32,
        'homeSectionPaddingBottom': 38,
    },
}


def site_ui_config(config):
    raw = config.get('ui') or {}
    if not isinstance(raw, dict):
        raise ValueError("ui must be an object")
    result = copy.deepcopy(SITE_UI_DEFAULTS)
    for section, defaults in SITE_UI_DEFAULTS.items():
        values = raw.get(section)
        if values is None:
            continue
        if not isinstance(values, dict):
            raise ValueError("ui.%s must be an object" % section)
        for key, default in defaults.items():
            if key not in values:
                continue
            value = values[key]
            if isinstance(default, (int, float)) and not isinstance(value, bool):
                if not isinstance(value, (int, float)):
                    raise ValueError("ui.%s.%s must be a number" % (section, key))
                result[section][key] = value
            else:
                result[section][key] = value
    layout = result['layout']
    if layout['sidebarMinWidth'] > layout['sidebarWidth'] or layout['sidebarWidth'] > layout['sidebarMaxWidth']:
        raise ValueError("ui.layout requires sidebarMinWidth <= sidebarWidth <= sidebarMaxWidth")
    return result


def site_ui_css_variables(ui):
    layout = ui['layout']
    spacing = ui['spacing']
    return {
        '--site-sidebar-width': '%spx' % layout['sidebarWidth'],
        '--site-sidebar-min-width': '%spx' % layout['sidebarMinWidth'],
        '--site-sidebar-max-width': '%spx' % layout['sidebarMaxWidth'],
        '--site-topbar-height': '%spx' % layout['topbarHeight'],
        '--ui-sheet-max-width': '%spx' % layout['sheetMaxWidth'],
        '--ui-doc-main-max-width': '%spx' % layout['docMainMaxWidth'],
        '--ui-toc-width': '%spx' % layout['tocWidth'],
        '--ui-toc-collapsed-width': '%spx' % layout['tocCollapsedWidth'],
        '--ui-main-padding-x': '%spx' % spacing['mainPaddingX'],
        '--ui-main-padding-top': '%spx' % spacing['mainPaddingTop'],
        '--ui-sheet-min-height-offset': '%spx' % spacing['sheetMinHeightOffset'],
        '--ui-doc-padding-top': '%spx' % spacing['docPaddingTop'],
        '--ui-doc-padding-bottom': '%spx' % spacing['docPaddingBottom'],
        '--ui-doc-padding-inline': '%spx' % spacing['docPaddingInline'],
        '--ui-doc-column-gap': '%spx' % spacing['docColumnGap'],
        '--ui-home-hero-padding-top': '%spx' % spacing['homeHeroPaddingTop'],
        '--ui-home-hero-padding-bottom': '%spx' % spacing['homeHeroPaddingBottom'],
        '--ui-home-padding-inline': '%spx' % spacing['homePaddingInline'],
        '--ui-home-section-padding-top': '%spx' % spacing['homeSectionPaddingTop'],
        '--ui-home-section-padding-bottom': '%spx' % spacing['homeSectionPaddingBottom'],
    }


def site_ui_style_markup(site):
    variables = site_ui_css_variables(site_ui_config(site))
    body = ''.join('%s:%s;' % (key, value) for key, value in variables.items())
    return '<style id="siteUiTokens">:root{%s}</style>' % body


def site_ui_script_markup(site):
    return '<script>window.ZUFYDOCS_UI=%s;</script>' % json.dumps(
        site_ui_config(site), ensure_ascii=False, separators=(',', ':')
    )


def site_full_source_config(site):
    raw = site.get('full_source', {})
    if raw is False:
        return {'enabled': False, 'label': '', 'path': '', 'href': ''}
    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise ValueError("full_source must be an object or false")
    prefix = site.get('_route_prefix') or ''
    path = str(raw.get('path') or 'source.md').replace('\\', '/').lstrip('/')
    if path.endswith('/'):
        path += 'index.md'
    normalized = posixpath.normpath(prefix + path)
    if normalized in ('.', '..') or normalized.startswith('../') or posixpath.isabs(normalized):
        raise ValueError("invalid full_source.path: %s" % path)
    return {
        'enabled': bool(raw.get('enabled', True)),
        'label': str(raw.get('label') or t('site_full_source')),
        'path': normalized,
        'href': str(raw.get('href') or ''),
    }


def site_relative_file(from_route, target_file):
    start = from_route.strip('/') or '.'
    return posixpath.relpath(target_file.lstrip('/'), start=start)


def build_full_source_text(site, pages):
    title = str(site.get('title') or 'Docs')
    language = str(site.get('_html_lang') or '')
    english = language.lower().startswith('en')
    heading = ('%s complete documentation' % title) if english else ('%s 完整文档' % title)
    description = str(site.get('description') or '').strip()
    parts = ['# ' + heading, '']
    if description:
        parts.extend(['> ' + description, ''])
    for page in pages:
        content = str(page.get('raw') or '').strip()
        if not content:
            content = '# %s' % page['title']
        elif not re.match(r'^#\s+', content, re.UNICODE):
            content = '# %s\n\n%s' % (page['title'], content)
        parts.extend(['---', '', content, ''])
    return '\n'.join(parts).rstrip() + '\n'


def expand_site_source_buttons(markdown_text, site, current_route):
    config = site_full_source_config(site)
    if not config['enabled']:
        return markdown_text
    href = config['href'] or site_relative_file(current_route, config['path'])

    def replace(match):
        label = (match.group(1) or '').strip() or config['label']
        return (
            '<div class="site-source-action"><a class="site-source-button" href="%s" '
            'target="_blank" rel="noreferrer">%s</a></div>'
            % (escape_attr(href), escape_html(label))
        )

    return re.sub(r'^\s*###source_button(?:\s*:\s*(.*?))?\s*$', replace, markdown_text, flags=re.MULTILINE)


def site_runtime_settings(config):
    raw = config.get('settings') or {}
    if not isinstance(raw, dict):
        raise ValueError("settings must be an object")
    result = dict(SITE_SETTINGS_DEFAULTS)
    for key in SITE_SETTINGS_DEFAULTS:
        if key in raw:
            result[key] = bool(raw[key])
    return result


def site_markdown_config(config):
    raw = config.get('markdown') or {}
    if isinstance(raw, list):
        extensions = ['tables'] + [str(item) for item in raw]
        return list(dict.fromkeys(extensions)), {}
    if not isinstance(raw, dict):
        raise ValueError("markdown must be an object or array")
    extensions = ['tables'] + [str(item) for item in (raw.get('extensions') or [])]
    extensions = list(dict.fromkeys(extensions))
    configs = raw.get('configs') or {}
    if not isinstance(configs, dict):
        raise ValueError("markdown.configs must be an object")
    return extensions, configs


def site_component_enabled(config, name):
    components = config.get('components') or {}
    return bool(components.get(name, SITE_COMPONENT_DEFAULTS[name]))


def prepare_custom_web_assets(config, config_dir, out_dir):
    """Copy caller-supplied CSS/JS and return [(kind, output-relative-path)]."""
    result = []
    for kind, key in (('style', 'styles'), ('script', 'scripts')):
        for index, spec in enumerate(config.get(key, []) or []):
            if isinstance(spec, str):
                source_value = spec
                destination_rel = '' if os.path.isabs(spec) else spec.replace('\\', '/').lstrip('/')
                while destination_rel.startswith('./'):
                    destination_rel = destination_rel[2:]
            elif isinstance(spec, dict):
                source_value = spec.get('source')
                destination_rel = str(spec.get('dest') or '').replace('\\', '/').lstrip('/')
            else:
                raise ValueError("%s[%d] must be a path or an object" % (key, index))
            if not source_value:
                raise ValueError("%s[%d] requires source" % (key, index))
            source = os.path.abspath(source_value if os.path.isabs(source_value)
                                     else os.path.join(config_dir, source_value))
            if not os.path.isfile(source):
                raise FileNotFoundError("web asset not found: %s" % source_value)
            if not destination_rel:
                destination_rel = posixpath.join('assets', os.path.basename(source))
            parts = destination_rel.split('/')
            if any(part in ('', '.', '..') for part in parts):
                raise ValueError("invalid web asset destination: %s" % destination_rel)
            destination = os.path.join(out_dir, *parts)
            os.makedirs(os.path.dirname(destination), exist_ok=True)
            shutil.copy2(source, destination)
            record_generated_path(destination)
            result.append((kind, destination_rel))
    return result


def site_extra_asset_links(web_assets, root, kind):
    tags = []
    for asset_kind, path in web_assets:
        if asset_kind != kind:
            continue
        href = root + path
        if kind == 'style':
            tags.append('    <link rel="stylesheet" href="%s">' % escape_attr(href))
        else:
            tags.append('    <script src="%s"></script>' % escape_attr(href))
    return '\n'.join(tags)


def content_hash(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:10]


def build_runtime_assets(out_dir):
    css_text = CSS + '\n' + SITE_CSS
    js_text = localized_site_js()
    css_rel = 'assets/zufydocs/runtime-%s.css' % content_hash(css_text)
    js_rel = 'assets/zufydocs/runtime-%s.js' % content_hash(js_text)
    write_file(os.path.join(out_dir, *css_rel.split('/')), css_text)
    write_file(os.path.join(out_dir, *js_rel.split('/')), js_text)
    return {'css': css_rel, 'js': js_rel}


def build_search_assets(out_dir, items, config):
    search_cfg = ((config.get('build') or {}).get('search') or {})
    shard_size = int(search_cfg.get('shard_size') or 200)
    shard_size = max(1, shard_size)
    weights = {
        'title': 8,
        'page': 4,
        'group': 2,
        'description': 2,
        'text': 1,
        'prefix': 3,
    }
    for key, value in (search_cfg.get('weights') or {}).items():
        if key in weights:
            weights[key] = max(0, float(value))
    shard_paths = []
    shard_dir = os.path.join(out_dir, 'search')
    os.makedirs(shard_dir, exist_ok=True)
    for index in range(0, len(items), shard_size):
        shard = items[index:index + shard_size]
        payload = json.dumps(shard, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
        filename = 'shard-%03d-%s.js' % (index // shard_size, content_hash(payload))
        shard_path = 'search/' + filename
        entry_payload = json.dumps(
            {'path': shard_path, 'items': shard},
            ensure_ascii=False,
            separators=(',', ':'),
        ).replace('</', '<\\/')
        script = (
            '(window.ZUFYDOCS_SEARCH_SHARDS=window.ZUFYDOCS_SEARCH_SHARDS||[]).push(%s);\n'
            % entry_payload
        )
        write_file(os.path.join(shard_dir, filename), script)
        shard_paths.append(shard_path)
    meta_data = {
        'shards': shard_paths,
        'weights': weights,
        'prefix': bool(search_cfg.get('prefix', True)),
    }
    meta_data['version'] = content_hash(
        json.dumps(meta_data, ensure_ascii=False, separators=(',', ':'))
    )
    meta_payload = json.dumps(meta_data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    meta_filename = 'meta-%s.js' % content_hash(meta_payload)
    write_file(
        os.path.join(shard_dir, meta_filename),
        'window.ZUFYDOCS_SEARCH_META=%s;\n' % meta_payload,
    )
    write_file(
        os.path.join(out_dir, 'search.json'),
        json.dumps(items, ensure_ascii=False, separators=(',', ':')),
    )
    return 'search/' + meta_filename


def site_style_assets_html(runtime_assets, web_assets, root, ui_markup=''):
    if runtime_assets:
        parts = ['    <link rel="stylesheet" href="%s">' % escape_attr(root + runtime_assets['css'])]
    else:
        parts = ['    <style>\n' + CSS + '\n' + SITE_CSS + '\n    </style>']
    extra = site_extra_asset_links(web_assets, root, 'style')
    if extra:
        parts.append(extra)
    if ui_markup:
        parts.append('    ' + ui_markup)
    return '\n'.join(parts)


def site_script_assets_html(runtime_assets, web_assets, root, search_meta_path=''):
    parts = []
    if search_meta_path:
        parts.append(
            '    <script>window.ZUFYDOCS_SEARCH_META_URL=%s;</script>'
            % json.dumps(root + search_meta_path)
        )
    if runtime_assets:
        parts.append('    <script src="%s"></script>' % escape_attr(root + runtime_assets['js']))
    else:
        parts.append('    <script>\n' + localized_site_js() + '\n    </script>')
    extra = site_extra_asset_links(web_assets, root, 'script')
    if extra:
        parts.append(extra)
    return '\n'.join(parts)


def load_custom_template(site, name, config_dir):
    templates = site.get('templates') or {}
    value = templates.get(name) if isinstance(templates, dict) else None
    if not value:
        return ''
    path = value if os.path.isabs(value) else os.path.join(config_dir, value)
    path = os.path.abspath(path)
    if not os.path.isfile(path):
        raise FileNotFoundError("template not found: %s" % value)
    with open(path, 'r', encoding='utf-8-sig') as f:
        return f.read()


def apply_custom_template(template, values):
    for key, value in values.items():
        template = template.replace('{{' + key + '}}', str(value))
    return template


def resolve_site_href(value, current_route, page_routes, route_prefix=''):
    value = str(value or '').strip()
    if is_external_url(value):
        return value or '#'
    path, sep, fragment = value.partition('#')
    route = normalize_site_route(path)
    if route not in page_routes and route_prefix:
        prefixed = normalize_site_route(route_prefix + route)
        if prefixed in page_routes:
            route = prefixed
    if route in page_routes:
        return site_relative_url(current_route, route) + (sep + fragment if sep else '')
    return site_root_prefix(current_route) + value.lstrip('/')


def record_generated_path(path):
    if GENERATED_TRACKER is None:
        return
    absolute = os.path.abspath(path)
    if os.path.isdir(absolute):
        for current, _, files in os.walk(absolute):
            for filename in files:
                GENERATED_TRACKER.add(os.path.join(current, filename))
    else:
        GENERATED_TRACKER.add(absolute)


def copy_site_asset(source, destination):
    if os.path.abspath(source) == os.path.abspath(destination):
        return
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    if os.path.isdir(source):
        shutil.copytree(source, destination, dirs_exist_ok=True)
    else:
        shutil.copy2(source, destination)
    record_generated_path(destination)


def prepare_site_assets(config, config_dir, out_dir):
    """Copy declarative asset directories and return source-root mappings."""
    mappings = []
    for index, spec in enumerate(config.get('assets', []) or []):
        if isinstance(spec, str):
            source_rel = destination_rel = spec
        elif isinstance(spec, dict):
            source_rel = spec.get('source') or spec.get('from')
            destination_rel = spec.get('dest') or spec.get('to') or source_rel
        else:
            raise ValueError("assets[%d] must be a path or an object" % index)
        if not source_rel or not destination_rel:
            raise ValueError("assets[%d] requires source and dest" % index)
        destination_parts = destination_rel.replace('\\', '/').strip('/').split('/')
        if not destination_parts or any(part in ('', '.', '..') for part in destination_parts):
            raise ValueError("invalid asset destination: %s" % destination_rel)
        source_abs = os.path.abspath(os.path.join(config_dir, source_rel))
        if not os.path.exists(source_abs):
            raise FileNotFoundError("asset path not found: %s" % source_rel)
        destination_abs = os.path.abspath(os.path.join(out_dir, *destination_parts))
        copy_site_asset(source_abs, destination_abs)
        mappings.append((source_abs, '/'.join(destination_parts)))
    return mappings


def rewrite_site_markup(soup, page, page_source_map, asset_mappings, fallback_source_map=None):
    """Rewrite manifest Markdown links and configured local assets."""
    for tag in soup.find_all(['a', 'img', 'source']):
        attr = 'href' if tag.name == 'a' else 'src'
        if not tag.has_attr(attr):
            continue
        value = str(tag.get(attr) or '')
        if not value or value.startswith('#') or value.startswith('//') or re.match(r'^[a-zA-Z][a-zA-Z0-9+.\-]*:', value):
            continue
        parsed = urllib.parse.urlsplit(value)
        raw_path = urllib.parse.unquote(parsed.path)
        if not raw_path:
            continue
        candidate = os.path.abspath(os.path.join(os.path.dirname(page['source_abs']), raw_path))
        replacement = None

        if tag.name == 'a' and os.path.splitext(candidate)[1].lower() in ('.md', '.markdown'):
            target_route = page_source_map.get(os.path.normcase(candidate))
            if target_route is None and fallback_source_map:
                target_route = fallback_source_map.get(os.path.normcase(candidate))
            if target_route is not None:
                replacement = site_relative_url(page['route'], target_route)

        if replacement is None:
            for source_root, destination_root in asset_mappings:
                try:
                    inside = os.path.commonpath([os.path.normcase(candidate), os.path.normcase(source_root)])
                except ValueError:
                    continue
                if inside != os.path.normcase(source_root):
                    continue
                relative = os.path.relpath(candidate, source_root).replace('\\', '/')
                replacement = site_root_prefix(page['route']) + posixpath.join(destination_root, relative)
                break

        if replacement is not None:
            tag[attr] = urllib.parse.urlunsplit(('', '', replacement, parsed.query, parsed.fragment))


def _site_page(source_file, title, description, route, raw, group, order, kind='doc'):
    return {
        'source_abs': source_file,
        'title': title,
        'description': description or '',
        'route': route,
        'raw': raw,
        'group_id': group['id'],
        'group_title': group['title'],
        'order': order,
        'kind': kind,
    }


def load_site_model(config, config_dir, variables=None, route_prefix=''):
    if not isinstance(config, dict):
        raise ValueError("site configuration root must be an object")
    prefix = normalize_site_route(route_prefix)
    nav_config = config.get('nav') or []
    if not nav_config and config.get('pages'):
        if not isinstance(config['pages'], list):
            raise ValueError("pages must be an array")
        nav_config = [{
            'id': 'pages',
            'title': config.get('pages_title') or config.get('title') or 'Pages',
            'items': config['pages'],
        }]
    if not isinstance(nav_config, list):
        raise ValueError("nav must be an array")

    pages = []
    groups = []
    page_source_map = {}
    order = 0

    def load_nav_node(item, path):
        nonlocal order
        if not isinstance(item, dict):
            raise ValueError("%s must be an object" % path)
        title = str(item.get('title') or '').strip()
        explicit_children_cfg = item.get('children') or []
        if not isinstance(explicit_children_cfg, list):
            raise ValueError("%s.children must be an array" % path)

        if item.get('href') and not item.get('source'):
            children = [
                load_nav_node(child, "%s.children[%d]" % (path, child_index))
                for child_index, child in enumerate(explicit_children_cfg)
            ]
            return {
                'title': title or str(item['href']),
                'href': str(item['href']),
                'external': True,
                'children': children,
            }
        if not item.get('source'):
            if not explicit_children_cfg:
                raise ValueError("%s requires source, href, or children" % path)
            if not title:
                raise ValueError("%s requires a title" % path)
            return {
                'title': title,
                'href': '',
                'external': False,
                'page': None,
                'children': [
                    load_nav_node(child, "%s.children[%d]" % (path, child_index))
                    for child_index, child in enumerate(explicit_children_cfg)
                ],
            }

        source_abs = os.path.abspath(os.path.join(config_dir, str(item['source'])))
        if not os.path.isfile(source_abs):
            raise FileNotFoundError("Markdown source not found: %s" % item['source'])
        with open(source_abs, 'r', encoding='utf-8-sig') as f:
            markdown_text = apply_vars(f.read(), variables)
        base_title = title or extract_title(markdown_text, os.path.splitext(os.path.basename(source_abs))[0])
        description = str(item.get('description') or '').strip()
        raw_route = item.get('route') or os.path.splitext(os.path.basename(source_abs))[0] + '/'
        base_route = normalize_site_route(prefix + str(raw_route))
        preamble, chapters = parse_chapters(markdown_text)
        explicit_children = [
            load_nav_node(child, "%s.children[%d]" % (path, child_index))
            for child_index, child in enumerate(explicit_children_cfg)
        ]

        if item.get('split_chapters') and chapters:
            overview = _site_page(
                source_abs, base_title, description, base_route, preamble, group, order, 'overview'
            )
            pages.append(overview)
            page_source_map.setdefault(os.path.normcase(source_abs), base_route)
            order += 1
            chapter_nodes = []
            for chapter_index, chapter in enumerate(chapters):
                segment = chapter.get('slug') or str(chapter_index + 1)
                chapter_route = normalize_site_route(base_route + segment + '/')
                chapter_page = _site_page(
                    source_abs,
                    chapter['title'],
                    chapter.get('desc', ''),
                    chapter_route,
                    chapter['content'],
                    group,
                    order,
                    'chapter',
                )
                pages.append(chapter_page)
                chapter_nodes.append({
                    'title': chapter['title'],
                    'page': chapter_page,
                    'external': False,
                    'children': [],
                })
                order += 1
            return {
                'title': base_title,
                'page': overview,
                'external': False,
                'children': chapter_nodes + explicit_children,
            }

        page = _site_page(
            source_abs, base_title, description, base_route, markdown_text, group, order
        )
        pages.append(page)
        page_source_map.setdefault(os.path.normcase(source_abs), base_route)
        order += 1
        return {
            'title': base_title,
            'page': page,
            'external': False,
            'children': explicit_children,
        }

    for group_index, group_cfg in enumerate(nav_config):
        if not isinstance(group_cfg, dict):
            raise ValueError("nav[%d] must be an object" % group_index)
        group = {
            'id': str(group_cfg.get('id') or ('group-%d' % (group_index + 1))),
            'title': str(group_cfg.get('title') or '').strip(),
            'description': str(group_cfg.get('description') or '').strip(),
            'items': [],
        }
        if not group['title']:
            raise ValueError("nav[%d] requires a title" % group_index)
        items = group_cfg.get('items') or []
        if not isinstance(items, list):
            raise ValueError("nav[%d].items must be an array" % group_index)
        for item_index, item in enumerate(items):
            group['items'].append(load_nav_node(item, "nav[%d].items[%d]" % (group_index, item_index)))
        groups.append(group)

    if not pages:
        raise ValueError(t('site_no_pages'))
    seen_routes = set()
    for page in pages:
        if page['route'] in ('', '/'):
            raise ValueError("documentation pages cannot use the home route")
        if page['route'] in seen_routes:
            raise ValueError("duplicate site route: %s" % page['route'])
        seen_routes.add(page['route'])
    return pages, groups, page_source_map


def load_site_content(config_path, variables=None):
    config_path = os.path.abspath(config_path)
    config_dir = os.path.dirname(config_path)
    with open(config_path, 'r', encoding='utf-8-sig') as f:
        config = json.load(f)
    pages, groups, page_source_map = load_site_model(config, config_dir, variables)
    return config, config_dir, pages, groups, page_source_map


def build_site_sidebar(site, groups, current_route, page_routes, home_enabled=True, first_route=None,
                       home_route='', home_active=None):
    title = str(site.get('title') or 'Docs')
    destination_route = home_route if home_enabled else (first_route or '')
    brand_href = site_relative_url(current_route or '', destination_route, 'index.html')
    if home_active is None:
        home_active = home_enabled and current_route == home_route
    mark = next((ch.upper() for ch in title if ch.isalnum()), 'D')
    parts = [
        '<aside class="site-sidebar" id="siteSidebar">',
        '  <a class="site-brand" href="%s"><span class="site-brand-mark">%s</span>'
        '<span class="site-brand-copy"><strong>%s</strong><small>%s</small></span></a>'
        % (escape_attr(brand_href), escape_html(mark), escape_html(title), escape_html(t('site_home'))),
        '  <div class="site-sidebar-scroll"><nav aria-label="%s">' % escape_attr(t('site_home')),
        '<div class="site-nav-indicator" id="siteNavIndicator" aria-hidden="true"></div>',
    ]
    if home_enabled:
        parts.append(
            '    <a class="site-nav-home" href="%s"%s><span>%s</span><span>&#8599;</span></a>'
            % (escape_attr(brand_href), ' aria-current="page"' if home_active else '', escape_html(t('site_home')))
        )

    def render_nav_node(item, depth):
        pad = '  ' * (depth + 2)
        html = []
        if item.get('external'):
            html.append(
                '%s<a class="site-nav-link site-nav-external" href="%s" target="_blank" rel="noreferrer">%s &#8599;</a>'
                % (pad, escape_attr(item['href']), escape_html(item['title']))
            )
        elif item.get('page'):
            page = item['page']
            href = resolve_site_href(page['route'], current_route or '', page_routes)
            active = current_route == page['route']
            html.append(
                '%s<a class="site-nav-link" href="%s"%s>%s</a>'
                % (
                    pad,
                    escape_attr(href),
                    ' aria-current="page"' if active else '',
                    escape_html(item['title']),
                )
            )
        else:
            html.append('%s<div class="site-nav-section-label">%s</div>' % (pad, escape_html(item['title'])))
        if item.get('children'):
            html.append('%s<div class="site-nav-children">' % pad)
            for child in item['children']:
                html.append(render_nav_node(child, depth + 1))
            html.append('%s</div>' % pad)
        return ''.join(html)

    for group in groups:
        parts.append('    <section class="site-nav-group"><h2>%s</h2>' % escape_html(group['title']))
        for item in group['items']:
            parts.append(render_nav_node(item, 0))
        parts.append('    </section>')
    parts.append('  </nav></div>')
    repo_url = site.get('repo_url')
    version = str(site.get('version') or '').strip()
    footer_parts = []
    full_source = site_full_source_config(site)
    version_html = ''
    if version:
        version_html = (
            '<div class="site-sidebar-version"><span>%s</span><strong>%s</strong></div>'
            % (escape_html(t('site_variant_version')), escape_html(version))
        )
    source_html = ''
    if full_source['enabled']:
        source_href = full_source['href'] or site_relative_file(
            current_route or '', full_source['path']
        )
        source_html = (
            '<a class="site-source-button site-sidebar-source" href="%s" target="_blank" '
            'rel="noreferrer" title="%s">%s</a>'
            % (
                escape_attr(source_href),
                escape_attr(t('site_full_source_open')),
                escape_html(full_source['label']),
            )
        )
    if version_html and source_html:
        footer_parts.append('<div class="site-sidebar-meta-row">%s%s</div>' % (version_html, source_html))
    elif version_html:
        footer_parts.append(version_html)
    elif source_html:
        footer_parts.append(source_html)
    if repo_url:
        repo_label = site.get('repo_label') or t('site_repo')
        footer_parts.append(
            '<a class="site-repo-link" href="%s" target="_blank" rel="noreferrer">'
            '<span>%s</span><span>&#8599;</span></a>'
            % (escape_attr(repo_url), escape_html(repo_label))
        )
    if footer_parts:
        parts.append('  <div class="site-sidebar-footer">%s</div>' % ''.join(footer_parts))
    parts.append(
        '  <div class="site-resize-handle" id="siteResizeHandle" role="separator" tabindex="0" '
        'aria-label="%s" aria-orientation="vertical" aria-valuemin="220" aria-valuemax="360" aria-valuenow="268"></div>'
        % escape_attr(t('site_resize_nav'))
    )
    parts.append('</aside>')
    return ''.join(parts)


def build_site_breadcrumb(site, page=None, home_enabled=True, home_route=''):
    title = str(site.get('title') or 'Docs')
    if page is None:
        current = '<span class="site-current">%s</span>' % escape_html(t('site_home'))
        group = ''
        root_brand = '<a href="%s">%s</a>' % (
            escape_attr(site_relative_url(home_route, home_route, 'index.html')),
            escape_html(title),
        )
    else:
        group = '<span>%s</span><span class="site-sep">&#8250;</span>' % escape_html(page['group_title'])
        current = '<span class="site-current">%s</span>' % escape_html(page['title'])
        if home_enabled:
            root_brand = '<a href="%s">%s</a>' % (
                escape_attr(site_relative_url(page['route'], home_route, 'index.html')),
                escape_html(title),
            )
        else:
            root_brand = '<span>%s</span>' % escape_html(title)
    return (
        '%s<span class="site-sep">&#8250;</span>%s%s'
        % (
            root_brand,
            group,
            current,
        )
    )


def build_site_settings_markup(site):
    if not site_component_enabled(site, 'settings'):
        return ''
    settings = site_runtime_settings(site)
    rows = []
    if site_component_enabled(site, 'reading_aid'):
        rows.append((
            'readingAid',
            t('site_setting_reading'),
            t('site_setting_reading_desc'),
            settings['reading_aid'],
        ))
    rows.extend([
        ('codeWrap', t('site_setting_wrap'), t('site_setting_wrap_desc'), settings['code_wrap']),
        ('motion', t('site_setting_motion'), t('site_setting_motion_desc'), settings['motion']),
    ])
    row_html = []
    for key, label, description, checked in rows:
        row_html.append(
            '<label class="site-setting-row"><span class="site-setting-copy"><strong>%s</strong>'
            '<small>%s</small></span><input type="checkbox" data-site-setting="%s"%s></label>'
            % (
                escape_html(label),
                escape_html(description),
                escape_attr(key),
                ' checked' if checked else '',
            )
        )
    return (
        '<div class="site-settings" id="siteSettings">'
        '<button class="site-icon-button" id="siteSettingsToggle" type="button" '
        'aria-controls="siteSettingsPanel" aria-expanded="false" '
        'title="%s" aria-label="%s">&#9881;</button>'
        '<div class="site-settings-panel" id="siteSettingsPanel" hidden>'
        '<div class="site-settings-head"><strong>%s</strong>'
        '<button class="site-settings-close" id="siteSettingsClose" type="button" '
        'aria-label="%s">&#10005;</button></div>%s'
        '<div class="site-settings-foot"><span class="site-settings-note">%s</span>'
        '<button class="site-settings-reset" id="siteSettingsReset" type="button">%s</button></div>'
        '</div></div>'
        % (
            escape_attr(t('site_settings')),
            escape_attr(t('site_open_settings')),
            escape_html(t('site_settings')),
            escape_attr(t('site_close_settings')),
            ''.join(row_html),
            escape_html(t('site_setting_saved')),
            escape_html(t('site_setting_reset')),
        )
    )


def site_settings_defaults_markup(site):
    settings = site_runtime_settings(site)
    values = {
        'readingAid': settings['reading_aid'],
        'codeWrap': settings['code_wrap'],
        'motion': settings['motion'],
    }
    return '<script type="application/json" id="siteSettingsDefaults">%s</script>' % json.dumps(
        values, separators=(',', ':')
    )


def locale_flag_svg(locale):
    code = str(locale or '').lower().replace('_', '-').split('-')[0]
    flags = {
        'zh': '<svg viewBox="0 0 24 16"><rect width="24" height="16" rx="2" fill="#de2910"/><path d="m5 3 1 2.2 2.4.3-1.8 1.6.5 2.3L5 8.2 2.9 9.4l.5-2.3L1.6 5.5 4 5.2z" fill="#ffde00"/></svg>',
        'en': '<svg viewBox="0 0 24 16"><rect width="24" height="16" rx="2" fill="#fff"/><path d="M0 2h24M0 6h24M0 10h24M0 14h24" stroke="#d9534f" stroke-width="2"/><rect width="11" height="8" rx="2" fill="#31569b"/><circle cx="3" cy="2.5" r=".7" fill="#fff"/><circle cx="7" cy="2.5" r=".7" fill="#fff"/><circle cx="5" cy="5.5" r=".7" fill="#fff"/></svg>',
        'ru': '<svg viewBox="0 0 24 16"><rect width="24" height="16" rx="2" fill="#fff"/><path d="M0 5.3h24v5.4H0z" fill="#1c57a5"/><path d="M0 10.7h24V14a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2z" fill="#d52b1e"/></svg>',
        'de': '<svg viewBox="0 0 24 16"><rect width="24" height="16" rx="2" fill="#f5cf25"/><path d="M2 0h20a2 2 0 0 1 2 2v3.3H0V2a2 2 0 0 1 2-2z" fill="#111"/><path d="M0 5.3h24v5.4H0z" fill="#d52b2a"/></svg>',
        'fr': '<svg viewBox="0 0 24 16"><rect width="24" height="16" rx="2" fill="#fff"/><path d="M2 0h6v16H2a2 2 0 0 1-2-2V2a2 2 0 0 1 2-2z" fill="#2b56a5"/><path d="M16 0h6a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-6z" fill="#e33b47"/></svg>',
        'es': '<svg viewBox="0 0 24 16"><rect width="24" height="16" rx="2" fill="#d83b3e"/><rect y="4" width="24" height="8" fill="#f3c637"/></svg>',
        'ja': '<svg viewBox="0 0 24 16"><rect width="24" height="16" rx="2" fill="#fff"/><circle cx="12" cy="8" r="4" fill="#d9383a"/></svg>',
        'ko': '<svg viewBox="0 0 24 16"><rect width="24" height="16" rx="2" fill="#fff"/><path d="M7.8 9.1a4.4 4.4 0 0 1 8.4 0 4.4 4.4 0 0 1-8.4 0z" fill="#d93b47"/><path d="M16.2 9.1a4.4 4.4 0 0 1-8.4 0 4.4 4.4 0 0 1 8.4 0z" fill="#31569b"/></svg>',
    }
    return flags.get(code, '<svg viewBox="0 0 24 16"><rect x=".5" y=".5" width="23" height="15" rx="2" fill="currentColor" opacity=".12"/><circle cx="12" cy="8" r="4.5" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M3 8h18M12 3.5c2.5 2.7 2.5 6.3 0 9M12 3.5c-2.5 2.7-2.5 6.3 0 9" fill="none" stroke="currentColor" stroke-width="1"/></svg>')


def build_variant_selectors(site, current_route):
    variants = site.get('_variants') or []
    current = site.get('_variant_meta') or {}
    if len(variants) < 2 or not site_component_enabled(site, 'variant_switcher'):
        return ''
    parts = []
    current_prefix = current.get('route_prefix') or ''
    local_route = current_route[len(current_prefix):] \
        if current_prefix and current_route.startswith(current_prefix) else current_route
    locale_page_targets = (site.get('_locale_targets') or {}).get(local_route) or {}

    def options_for(field, label_field, other_field):
        values = []
        for variant in variants:
            value = variant.get(field) or ''
            if value and value not in values:
                values.append(value)
        if len(values) < 2 or not current.get(field):
            return []
        options = []
        for value in values:
            target = None
            for variant in variants:
                if variant.get(field) == value and variant.get(other_field) == current.get(other_field):
                    target = variant
                    break
            if target is None:
                target = next((variant for variant in variants if variant.get(field) == value), None)
            if target is None:
                continue
            if field == 'locale' and value in locale_page_targets:
                target_route = locale_page_targets[value]
            else:
                target_route = target['home_route'] if target.get('home_enabled') else target['first_route']
            href = site_relative_url(current_route, target_route, 'index.html')
            options.append(
                (value, target.get(label_field) or value, href, value == current.get(field))
            )
        return options

    locale_options = options_for('locale', 'locale_label', 'version')
    locale_html = ''
    if locale_options:
        current_option = next((item for item in locale_options if item[3]), locale_options[0])
        items = []
        for value, label, href, selected in locale_options:
            items.append(
                '<button class="site-locale-option" type="button" role="option" aria-selected="%s" '
                'data-locale="%s" data-href="%s">%s<span>%s</span></button>'
                % (
                    'true' if selected else 'false',
                    escape_attr(value),
                    escape_attr(href),
                    locale_flag_svg(value),
                    escape_html(label),
                )
            )
        locale_html = (
            '<div class="site-locale-picker" id="siteLocalePicker">'
            '<button class="site-locale-button" id="siteLocaleButton" type="button" aria-haspopup="listbox" '
            'aria-expanded="false" aria-controls="siteLocaleMenu">%s<span>%s</span><i aria-hidden="true">&#9662;</i></button>'
            '<div class="site-locale-menu" id="siteLocaleMenu" role="listbox" aria-label="%s" hidden>%s</div></div>'
            % (
                locale_flag_svg(current_option[0]),
                escape_html(current_option[1]),
                escape_attr(t('site_variant_locale')),
                ''.join(items),
            )
        )

    version_options = options_for('version', 'version_label', 'locale')
    version_html = ''
    if version_options:
        option_tags = ''.join(
            '<option value="%s"%s>%s</option>'
            % (escape_attr(href), ' selected' if selected else '', escape_html(label))
            for _, label, href, selected in version_options
        )
        version_html = (
            '<label class="site-variant-control"><span>%s</span>'
            '<select aria-label="%s" onchange="if(this.value)window.location.href=this.value">%s</select></label>'
            % (escape_html(t('site_variant_version')), escape_attr(t('site_variant_version')), option_tags)
        )
    if locale_html:
        parts.append(locale_html)
    if version_html:
        parts.append(version_html)
    return '<div class="site-variant-selectors">%s</div>' % ''.join(parts)


def site_search_icon_markup():
    return (
        '<span class="site-search-icon" aria-hidden="true">'
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round"><circle cx="11" cy="11" r="7"></circle>'
        '<path d="m20 20-3.8-3.8"></path></svg></span>'
    )


def build_locale_boot_markup(site, current_route):
    meta = site.get('_variant_meta') or {}
    if not meta.get('implicit_locale') or not site.get('_auto_locale'):
        return ''
    prefix = meta.get('route_prefix') or ''
    local_route = current_route[len(prefix):] if prefix and current_route.startswith(prefix) else current_route
    targets = (site.get('_locale_targets') or {}).get(local_route) or {}
    current_locale = meta.get('locale') or ''
    if len(targets) < 2 or not current_locale:
        return ''
    hrefs = {
        locale: site_relative_url(current_route, route, 'index.html')
        for locale, route in targets.items()
    }
    fallback = site.get('_default_locale') or 'en'
    data = {
        'current': current_locale,
        'fallback': fallback,
        'targets': hrefs,
    }
    return (
        '<script>(function(){var d=%s;try{'
        'var saved=localStorage.getItem("zufydocs-site-locale");'
        'var prefs=saved?[saved]:(navigator.languages||[navigator.language||"en"]);'
        'var chosen="";for(var i=0;i<prefs.length&&!chosen;i++){var p=String(prefs[i]).toLowerCase();'
        'var keys=Object.keys(d.targets);for(var j=0;j<keys.length;j++){var k=keys[j].toLowerCase();'
        'if(p===k||p.indexOf(k+"-")===0){chosen=keys[j];break;}}}'
        'if(!chosen)chosen=d.fallback;if(!d.targets[chosen])chosen=d.current;'
        'if(chosen&&chosen!==d.current){location.replace(d.targets[chosen]+location.search+location.hash);}'
        '}catch(e){}})();</script>'
        % json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    )


def build_site_topbar(site, breadcrumb, current_route='', variant_selectors=''):
    parts = ['<header class="site-topbar">']
    if site_component_enabled(site, 'sidebar'):
        parts.append(
            '  <button class="site-icon-button" id="siteNavToggle" type="button" aria-controls="siteSidebar" '
            'aria-expanded="true" aria-label="%s">&#9776;</button>' % escape_attr(t('site_collapse_nav'))
        )
    parts.append('  <div class="site-breadcrumb">%s</div>' % breadcrumb)
    if site_component_enabled(site, 'search'):
        parts.append(
            '  <div class="site-search" id="siteSearch"><div class="site-search-input-wrap">'
            + site_search_icon_markup() +
            '<input id="siteSearchInput" type="search" placeholder="%s" autocomplete="off" spellcheck="false" aria-label="%s">'
            '<kbd>%s</kbd></div><div class="site-search-results" id="siteSearchResults" role="listbox"></div></div>'
            % (
                escape_attr(t('site_search')),
                escape_attr(t('site_search')),
                escape_html(t('site_search_shortcut')),
            )
        )
    if variant_selectors:
        parts.append(variant_selectors)
    if site_component_enabled(site, 'theme'):
        parts.append(
            '  <button class="site-icon-button site-theme-button" id="siteThemeToggle" type="button" title="%s">&#9789;</button>'
            % escape_attr(t('theme_title'))
        )
    parts.append(build_site_settings_markup(site))
    parts.append('</header>')
    return ''.join(parts)


def localized_site_js():
    js = SITE_JS
    values = {
        '__SITE_THEME_TITLE__': t('theme_title'),
        '__SITE_EXPAND_NAV__': t('site_expand_nav'),
        '__SITE_COLLAPSE_NAV__': t('site_collapse_nav'),
        '__SITE_OPEN_NAV__': t('site_open_nav'),
        '__SITE_CLOSE_NAV__': t('site_close_nav'),
        '__SITE_COPIED__': t('copied'),
        '__SITE_COPY__': t('copy'),
        '__SITE_SEARCH_HINT__': t('site_search_hint'),
        '__SITE_SEARCH_LOADING__': t('search_updating'),
        '__SITE_SEARCH_EMPTY__': t('search_empty'),
        '__SITE_SEARCH_FAILED__': t('search_failed'),
        '__IMAGE_PREVIEW__': t('image_preview'),
        '__IMAGE_CLOSE__': t('image_preview_close'),
        '__IMAGE_PREV__': t('image_preview_prev'),
        '__IMAGE_NEXT__': t('image_preview_next'),
        '__IMAGE_ZOOM_IN__': t('image_preview_zoom_in'),
        '__IMAGE_ZOOM_OUT__': t('image_preview_zoom_out'),
        '__IMAGE_RESET__': t('image_preview_reset'),
    }
    for key, value in values.items():
        js = js.replace(key, value)
    return js


def render_site_template(*, title, description, icon_html, html_lang, theme, root, route,
                         sidebar, breadcrumb, content, footer, raw_source='', body_classes='',
                         styles_html, scripts_html, settings_markup='', runtime_settings=None,
                         settings_defaults_markup='', variant_selectors='', locale_boot='',
                         ui_config_markup=''):
    runtime_settings = runtime_settings or dict(SITE_SETTINGS_DEFAULTS)
    html = SITE_TEMPLATE
    replacements = {
        '__HTML_LANG__': escape_attr(html_lang),
        '__THEME__': escape_attr(theme),
        '__SITE_MOTION__': 'on' if runtime_settings.get('motion', True) else 'off',
        '__DESCRIPTION__': escape_attr(description),
        '__TITLE__': escape_html(title),
        '__ICON__': icon_html.rstrip(),
        '__UI_CONFIG__': ui_config_markup,
        '__STYLE_ASSETS__': styles_html,
        '__BODY_CLASSES__': escape_attr(body_classes),
        '__SETTINGS_DEFAULTS__': settings_defaults_markup,
        '__ROOT__': escape_attr(root),
        '__ROUTE__': escape_attr(route),
        '__SIDEBAR__': sidebar,
        '__TOGGLE_NAV_LABEL__': escape_attr(t('site_collapse_nav')),
        '__BREADCRUMB__': breadcrumb,
        '__VARIANT_SELECTORS__': variant_selectors,
        '__LOCALE_BOOT__': locale_boot,
        '__SEARCH_ICON__': site_search_icon_markup(),
        '__SEARCH_PLACEHOLDER__': escape_attr(t('site_search')),
        '__SHORTCUT__': escape_html(t('site_search_shortcut')),
        '__THEME_TITLE__': escape_attr(t('theme_title')),
        '__SETTINGS_MARKUP__': settings_markup,
        '__CONTENT__': content,
        '__FOOTER__': footer,
        '__BUILT__': escape_html(t('site_built')),
        '__BACK_TO_TOP__': escape_attr(t('back_to_top')),
        '__RAW_SOURCE__': raw_source,
        '__SCRIPT_ASSETS__': scripts_html,
    }
    for key, value in replacements.items():
        html = html.replace(key, str(value))
    return html


def strip_site_page_title(html_content):
    """The site template renders the page title; drop a leading Markdown H1."""
    soup = BeautifulSoup(html_content, 'html.parser')
    first_heading = soup.find(['h1', 'h2', 'h3'])
    if first_heading and first_heading.name == 'h1':
        first_heading.decompose()
    return str(soup)


def build_site_page_nav(pages, index, current_route, page_routes):
    parts = ['<nav class="site-page-nav" aria-label="Document navigation">']
    if index > 0:
        previous = pages[index - 1]
        parts.append(
            '<a class="prev" href="%s"><small>&#8592; %s</small><strong>%s</strong></a>'
            % (
                escape_attr(resolve_site_href(previous['route'], current_route, page_routes)),
                escape_html(t('site_previous')),
                escape_html(previous['title']),
            )
        )
    if index + 1 < len(pages):
        following = pages[index + 1]
        cls = 'next' if index > 0 else 'next next-only'
        parts.append(
            '<a class="%s" href="%s"><small>%s &#8594;</small><strong>%s</strong></a>'
            % (
                cls,
                escape_attr(resolve_site_href(following['route'], current_route, page_routes)),
                escape_html(t('site_next')),
                escape_html(following['title']),
            )
        )
    parts.append('</nav>')
    return ''.join(parts)


def render_site_document(page, pages, page_index, site, groups, page_routes,
                         page_source_map, asset_mappings, config_dir, out_dir, theme, toc_depth, icon_href,
                         web_assets=None, home_enabled=True, runtime_assets=None, search_meta_path=''):
    web_assets = web_assets or []
    markdown_extensions, markdown_configs = site_markdown_config(site)
    page_markdown = expand_site_source_buttons(page['raw'], site, page['route'])
    html_content = process_markdown(page_markdown, markdown_extensions, markdown_configs)
    html_content = strip_site_page_title(html_content)
    soup, toc_html = enhance_content(html_content, toc_depth=toc_depth)
    rewrite_site_markup(
        soup, page, page_source_map, asset_mappings, site.get('_global_source_map')
    )

    root = site_root_prefix(page['route'])
    output_file = site_route_output(out_dir, page['route'])
    out_page_dir = os.path.dirname(output_file)
    os.makedirs(out_page_dir, exist_ok=True)
    with open(os.path.join(out_page_dir, 'index.md'), 'w', encoding='utf-8') as f:
        f.write(page['raw'])
    record_generated_path(os.path.join(out_page_dir, 'index.md'))

    desc_html = '<p class="site-doc-lead">%s</p>' % escape_html(page['description']) if page['description'] else ''
    actions = ''
    if site_component_enabled(site, 'page_actions'):
        actions = (
            '<div class="site-page-actions">'
            '<button class="site-action" type="button" data-copy-source="#siteRawSource">%s</button>'
            '<a class="site-action" href="index.md" download>%s</a></div>'
            % (escape_html(t('site_copy_markdown')), escape_html(t('site_download_markdown')))
        )
    header = (
        '<header class="site-doc-header">'
        '<div class="site-doc-kicker"><span class="dot"></span>%s</div>'
        '<h1>%s</h1>%s%s</header>'
        % (
            escape_html(page['group_title']),
            escape_html(page['title']),
            desc_html,
            actions,
        )
    )
    raw_source = '<pre class="site-raw-source" id="siteRawSource">%s</pre>' % escape_html(page['raw'])
    reading_aid = build_reading_aid(page['raw']) if site_component_enabled(site, 'reading_aid') else ''
    prevnext = build_site_page_nav(pages, page_index, page['route'], page_routes) if site_component_enabled(site, 'page_navigation') else ''
    page_core = header + reading_aid + '<div class="site-prose">' + str(soup) + '</div>'
    page_body = page_core + prevnext
    toc = ''
    if site_component_enabled(site, 'toc') and toc_html:
        toc = (
            '<aside class="site-toc" id="siteToc">'
            '<div class="site-toc-head"><div class="site-toc-title">%s</div>'
            '<button class="site-toc-collapse" id="siteTocCollapse" type="button" aria-expanded="true" '
            'title="%s" aria-label="%s"><span>&#8250;</span></button></div>'
            '<div class="site-toc-indicator" id="siteTocIndicator" aria-hidden="true"></div>'
            '<div class="site-toc-body">%s</div></aside>'
            % (
                escape_html(t('site_toc')),
                escape_attr(t('collapse_toc')),
                escape_attr(t('collapse_toc')),
                toc_html,
            )
        )
    docs_sheet = (
        '<article class="site-sheet"><div class="site-doc-layout%s"><div class="site-doc-main">%s</div>%s</div></article>'
        % ('' if toc else ' no-toc', page_body, toc)
    )
    home_route = site.get('_home_route', '')
    sidebar = (build_site_sidebar(site, groups, page['route'], page_routes, home_enabled, pages[0]['route'],
                                  home_route=home_route)
               if site_component_enabled(site, 'sidebar') else '')
    breadcrumb = build_site_breadcrumb(site, page, home_enabled, home_route)
    variant_selectors = build_variant_selectors(site, page['route'])
    locale_boot = build_locale_boot_markup(site, page['route'])
    topbar = (build_site_topbar(site, breadcrumb, page['route'], variant_selectors)
              if site_component_enabled(site, 'topbar') else '')
    footer = str(site.get('footer') or site.get('title') or 'Docs')
    page_title = '%s · %s' % (page['title'], site.get('title') or 'Docs')
    icon_html = build_icon_html((root + icon_href) if icon_href and not is_external_url(icon_href) else icon_href)
    description = page['description'] or site.get('description') or page['title']
    extra_styles_html = site_extra_asset_links(web_assets, root, 'style')
    extra_scripts_html = site_extra_asset_links(web_assets, root, 'script')
    styles_html = site_style_assets_html(runtime_assets, web_assets, root, site_ui_style_markup(site))
    scripts_html = site_script_assets_html(runtime_assets, web_assets, root, search_meta_path)
    search_tag = (
        '<script>window.ZUFYDOCS_SEARCH_META_URL=%s;</script>'
        % json.dumps(root + search_meta_path)
        if site_component_enabled(site, 'search') and search_meta_path else ''
    )
    runtime_settings = site_runtime_settings(site)
    body_classes = []
    if runtime_settings.get('reading_aid') and site_component_enabled(site, 'reading_aid'):
        body_classes.append('site-show-reading-aid')
    if runtime_settings.get('code_wrap'):
        body_classes.append('site-code-wrap')
    for component, class_name in (
        ('sidebar', 'site-no-sidebar'),
        ('topbar', 'site-no-topbar'),
        ('search', 'site-no-search'),
        ('theme', 'site-no-theme'),
        ('footer', 'site-no-footer'),
        ('back_to_top', 'site-no-backtop'),
    ):
        if not site_component_enabled(site, component):
            body_classes.append(class_name)
    settings_markup = build_site_settings_markup(site)
    custom_template = load_custom_template(site, 'page', config_dir)
    layout = str(site.get('layout') or ('custom' if custom_template else 'docs')).lower()
    if layout not in ('docs', 'custom'):
        raise ValueError("layout must be 'docs' or 'custom'")
    if layout == 'custom':
        if not custom_template:
            raise ValueError("layout 'custom' requires templates.page")
        styles = styles_html
        scripts = site_ui_script_markup(site) + '\n' + site_settings_defaults_markup(site) + '\n' + scripts_html
        values = {
            'TITLE': page_title,
            'PAGE_TITLE': page['title'],
            'DESCRIPTION': description,
            'HTML_LANG': site.get('_html_lang') or t('html_lang'),
            'THEME': theme,
            'ROOT': root,
            'ROUTE': page['route'],
            'BODY_CLASSES': ' '.join(['site-body'] + body_classes),
            'ICON': icon_html.rstrip(),
            'STYLES': styles,
            'EXTRA_STYLES': extra_styles_html,
            'SEARCH_SCRIPT': search_tag,
            'SCRIPTS': scripts,
            'EXTRA_SCRIPTS': extra_scripts_html,
            'SIDEBAR': sidebar,
            'TOPBAR': topbar,
            'SETTINGS': settings_markup,
            'SETTINGS_DEFAULTS': site_settings_defaults_markup(site),
            'LOCALE_BOOT': locale_boot,
            'UI_CONFIG': site_ui_script_markup(site),
            'BREADCRUMB': breadcrumb,
            'CONTENT': page_core,
            'PAGE_BODY': page_core,
            'PREVNEXT': prevnext,
            'TOC': toc,
            'RAW_SOURCE': raw_source,
            'FOOTER': escape_html(footer) if site_component_enabled(site, 'footer') else '',
        }
        final_html = apply_custom_template(custom_template, values)
    else:
        final_html = render_site_template(
            title=page_title,
            description=description,
            icon_html=icon_html,
            html_lang=site.get('_html_lang') or t('html_lang'),
            theme=theme,
            root=root,
            route=page['route'],
            sidebar=sidebar,
            breadcrumb=breadcrumb if site_component_enabled(site, 'topbar') else '',
            content=docs_sheet,
            footer=escape_html(footer),
            raw_source=raw_source,
            body_classes=' '.join(body_classes),
            styles_html=styles_html,
            scripts_html=scripts_html,
            settings_markup=settings_markup if site_component_enabled(site, 'topbar') else '',
            runtime_settings=runtime_settings,
            settings_defaults_markup=site_settings_defaults_markup(site),
            variant_selectors=variant_selectors if site_component_enabled(site, 'topbar') else '',
            locale_boot=locale_boot,
            ui_config_markup=site_ui_script_markup(site),
        )
    write_file(output_file, final_html)

    search_items = build_search_items(soup, page['route'], page['title'], page['description'])
    for item in search_items:
        item['route'] = page['route']
        item['page'] = page['title']
        item['group'] = page['group_title']
        item['description'] = page['description']
        item['text'] = item.get('text', '')[:900]
        item.pop('url', None)
        item.pop('chapter', None)
    return search_items, output_file


def format_home_title(value):
    lines = str(value or '').splitlines() or ['']
    return '<br>'.join(escape_html(line) for line in lines)


def build_home_sample(home, config_dir, page_routes, current_route='', route_prefix=''):
    sample = home.get('sample')
    if not sample or not isinstance(sample, dict):
        return ''
    code = sample.get('code')
    if code is None and sample.get('source'):
        source_path = os.path.abspath(os.path.join(config_dir, str(sample['source'])))
        if not os.path.isfile(source_path):
            raise FileNotFoundError("home sample source not found: %s" % sample['source'])
        with open(source_path, 'r', encoding='utf-8-sig') as f:
            code = f.read()
    if code is None:
        return ''
    language = str(sample.get('language') or 'text')
    highlighted = highlight_code(code, language)
    code_html, _ = generate_code_html(language, highlighted, code)
    note = '<span>%s</span>' % escape_html(sample.get('note') or '')
    sample_link = sample.get('link') or {}
    if isinstance(sample_link, dict) and sample_link.get('href'):
        note += '<a href="%s">%s &#8594;</a>' % (
            escape_attr(resolve_site_href(sample_link['href'], current_route, page_routes, route_prefix)),
            escape_html(sample_link.get('label') or t('site_start')),
        )
    return (
        '<div class="site-sample"><div class="site-sample-bar">'
        '<span class="site-sample-dots" aria-hidden="true"><i></i><i></i><i></i></span>'
        '<span>%s</span><span>%s</span></div>%s'
        '<div class="site-sample-note">%s</div></div>'
        % (
            escape_html(sample.get('title') or 'example'),
            escape_html(language),
            code_html,
            note,
        )
    )


def build_home_paths(home, groups, page_routes, current_route='', route_prefix=''):
    def first_page(node):
        if node.get('page'):
            return node['page']
        for child in node.get('children') or []:
            found = first_page(child)
            if found:
                return found
        return None

    configured = home.get('paths')
    cards = []
    if configured:
        for index, path in enumerate(configured):
            href = resolve_site_href(path.get('href') or '#', current_route, page_routes, route_prefix)
            links = []
            for link in path.get('links') or []:
                link_href = resolve_site_href(link.get('href') or '#', current_route, page_routes, route_prefix)
                links.append('<a href="%s">%s</a>' % (escape_attr(link_href), escape_html(link.get('label') or link.get('href') or '')))
            cards.append(
                '<article class="site-path-card"><span class="site-path-icon">%02d /</span>'
                '<h3><a href="%s">%s &#8599;</a></h3><p>%s</p><div class="site-path-links">%s</div></article>'
                % (
                    index + 1,
                    escape_attr(href),
                    escape_html(path.get('title') or ''),
                    escape_html(path.get('description') or ''),
                    ''.join(links),
                )
            )
        return ''.join(cards)

    for index, group in enumerate(groups):
        navigable = [item for item in group['items'] if first_page(item)]
        if not navigable:
            continue
        first_href = resolve_site_href(first_page(navigable[0])['route'], current_route, page_routes, route_prefix)
        links = []
        for item in group['items'][:4]:
            if item.get('external'):
                item_href = item['href']
            else:
                target_page = first_page(item)
                if not target_page:
                    continue
                item_href = resolve_site_href(target_page['route'], current_route, page_routes, route_prefix)
            links.append('<a href="%s">%s</a>' % (escape_attr(item_href), escape_html(item['title'])))
        description = group.get('description') or ('%d %s' % (len(navigable), t('site_pages')))
        cards.append(
            '<article class="site-path-card"><span class="site-path-icon">%02d /</span>'
            '<h3><a href="%s">%s &#8599;</a></h3><p>%s</p><div class="site-path-links">%s</div></article>'
            % (
                index + 1,
                escape_attr(first_href),
                escape_html(group['title']),
                escape_html(description),
                ''.join(links),
            )
        )
    return ''.join(cards)


def render_site_home(site, config_dir, pages, groups, page_routes, out_dir, theme, icon_href,
                     page_source_map=None, asset_mappings=None, web_assets=None, toc_depth=3,
                     runtime_assets=None, search_meta_path='', home_route=''):
    web_assets = web_assets or []
    home = site.get('home') if isinstance(site.get('home'), dict) else {}
    title = str(site.get('title') or 'Docs')
    site_description = str(site.get('description') or '')
    hero_title = home.get('title') or title
    eyebrow = home.get('eyebrow') or site.get('version') or site_description or 'Documentation'
    description = home.get('description') or site_description
    home_search_soup = None
    root = site_root_prefix(home_route)
    route_prefix = site.get('_route_prefix') or ''

    if home.get('source'):
        source_path = os.path.abspath(os.path.join(config_dir, str(home['source'])))
        if not os.path.isfile(source_path):
            raise FileNotFoundError("home Markdown source not found: %s" % home['source'])
        with open(source_path, 'r', encoding='utf-8-sig') as f:
            home_markdown = f.read()
        home_markdown = expand_site_source_buttons(home_markdown, site, home_route)
        markdown_extensions, markdown_configs = site_markdown_config(site)
        home_html = process_markdown(home_markdown, markdown_extensions, markdown_configs)
        home_soup, _ = enhance_content(home_html, toc_depth=toc_depth)
        if page_source_map is not None and asset_mappings is not None:
            home_page = {
                'route': home_route,
                'source_abs': source_path,
            }
            rewrite_site_markup(
                home_soup, home_page, page_source_map, asset_mappings, site.get('_global_source_map')
            )
        sections = '<div class="site-home-markdown site-prose">%s</div>' % str(home_soup)
        home_search_soup = home_soup
    else:
        primary_href = home.get('primary_href')
        if not primary_href and pages:
            primary_href = pages[0]['route']
        secondary_href = home.get('secondary_href')
        actions = ''
        if primary_href:
            actions += '<a class="site-primary-button" href="%s">%s &#8594;</a>' % (
                escape_attr(resolve_site_href(primary_href, home_route, page_routes, route_prefix)),
                escape_html(home.get('primary_label') or t('site_start')),
            )
        if secondary_href:
            actions += '<a class="site-quiet-link" href="%s">%s &#8599;</a>' % (
                escape_attr(resolve_site_href(secondary_href, home_route, page_routes, route_prefix)),
                escape_html(home.get('secondary_label') or t('site_browse')),
            )
        sample = build_home_sample(home, config_dir, page_routes, home_route, route_prefix)
        hero = (
            '<section class="site-home-hero%s"><div class="site-home-copy">'
            '<div class="site-home-eyebrow">%s</div><h1>%s</h1>'
            '<p class="site-home-description">%s</p><div class="site-home-actions">%s</div>'
            '</div>%s</section>'
            % (
                '' if sample else ' no-sample',
                escape_html(eyebrow),
                format_home_title(hero_title),
                escape_html(description),
                actions,
                sample,
            )
        )
        path_cards = build_home_paths(home, groups, page_routes, home_route, route_prefix)
        sections = hero
        if path_cards:
            sections += (
                '<section class="site-home-section"><div class="site-home-section-head">'
                '<h2>%s</h2><span>%s</span></div><div class="site-path-grid">%s</div></section>'
                % (escape_html(home.get('paths_title') or t('site_browse')), escape_html(t('site_sections')), path_cards)
            )
        home_links = home.get('links') or []
        if home_links:
            link_html = []
            for link in home_links:
                href = resolve_site_href(link.get('href') or '#', home_route, page_routes, route_prefix)
                badge = '<small>%s</small>' % escape_html(link['badge']) if link.get('badge') else ''
                link_html.append(
                    '<a class="site-home-link" href="%s">%s%s<span>&#8594;</span></a>'
                    % (escape_attr(href), escape_html(link.get('label') or link.get('href') or ''), badge)
                )
            sections += (
                '<section class="site-home-section"><div class="site-home-links">%s</div></section>'
                % ''.join(link_html)
            )
    sheet = '<article class="site-sheet">%s</article>' % sections
    sidebar = (build_site_sidebar(site, groups, home_route, page_routes, True, pages[0]['route'],
                                  home_route=home_route, home_active=True)
               if site_component_enabled(site, 'sidebar') else '')
    breadcrumb = build_site_breadcrumb(site, None, True, home_route)
    variant_selectors = build_variant_selectors(site, home_route)
    locale_boot = build_locale_boot_markup(site, home_route)
    topbar = (build_site_topbar(site, breadcrumb, home_route, variant_selectors)
              if site_component_enabled(site, 'topbar') else '')
    footer = str(site.get('footer') or title)
    icon_html = build_icon_html(
        icon_href if is_external_url(icon_href) else (root + icon_href)
    )
    output_file = site_route_output(out_dir, home_route)
    extra_styles_html = site_extra_asset_links(web_assets, root, 'style')
    extra_scripts_html = site_extra_asset_links(web_assets, root, 'script')
    styles_html = site_style_assets_html(runtime_assets, web_assets, root, site_ui_style_markup(site))
    scripts_html = site_script_assets_html(runtime_assets, web_assets, root, search_meta_path)
    search_tag = (
        '<script>window.ZUFYDOCS_SEARCH_META_URL=%s;</script>'
        % json.dumps(root + search_meta_path)
        if site_component_enabled(site, 'search') and search_meta_path else ''
    )
    runtime_settings = site_runtime_settings(site)
    body_classes = []
    if runtime_settings.get('reading_aid') and site_component_enabled(site, 'reading_aid'):
        body_classes.append('site-show-reading-aid')
    if runtime_settings.get('code_wrap'):
        body_classes.append('site-code-wrap')
    for component, class_name in (
        ('sidebar', 'site-no-sidebar'),
        ('topbar', 'site-no-topbar'),
        ('search', 'site-no-search'),
        ('theme', 'site-no-theme'),
        ('footer', 'site-no-footer'),
        ('back_to_top', 'site-no-backtop'),
    ):
        if not site_component_enabled(site, component):
            body_classes.append(class_name)
    settings_markup = build_site_settings_markup(site)
    custom_template = load_custom_template(site, 'home', config_dir)
    layout = str(site.get('layout') or ('custom' if custom_template else 'docs')).lower()
    if layout not in ('docs', 'custom'):
        raise ValueError("layout must be 'docs' or 'custom'")
    if layout == 'custom':
        if not custom_template:
            raise ValueError("layout 'custom' requires templates.home")
        styles = styles_html
        scripts = site_ui_script_markup(site) + '\n' + site_settings_defaults_markup(site) + '\n' + scripts_html
        values = {
            'TITLE': title,
            'PAGE_TITLE': title,
            'DESCRIPTION': description,
            'HTML_LANG': site.get('_html_lang') or t('html_lang'),
            'THEME': theme,
            'ROOT': root,
            'ROUTE': home_route,
            'BODY_CLASSES': ' '.join(['site-body'] + body_classes),
            'ICON': icon_html.rstrip(),
            'STYLES': styles,
            'EXTRA_STYLES': extra_styles_html,
            'SEARCH_SCRIPT': search_tag,
            'SCRIPTS': scripts,
            'EXTRA_SCRIPTS': extra_scripts_html,
            'SIDEBAR': sidebar,
            'TOPBAR': topbar,
            'SETTINGS': settings_markup,
            'SETTINGS_DEFAULTS': site_settings_defaults_markup(site),
            'LOCALE_BOOT': locale_boot,
            'UI_CONFIG': site_ui_script_markup(site),
            'BREADCRUMB': breadcrumb,
            'CONTENT': sections,
            'HOME_CONTENT': sections,
            'FOOTER': escape_html(footer) if site_component_enabled(site, 'footer') else '',
        }
        html = apply_custom_template(custom_template, values)
    else:
        html = render_site_template(
            title=title,
            description=description,
            icon_html=icon_html,
            html_lang=site.get('_html_lang') or t('html_lang'),
            theme=theme,
            root=root,
            route=home_route,
            sidebar=sidebar,
            breadcrumb=breadcrumb if site_component_enabled(site, 'topbar') else '',
            content=sheet,
            footer=escape_html(footer),
            raw_source='',
            body_classes=' '.join(body_classes),
            styles_html=styles_html,
            scripts_html=scripts_html,
            settings_markup=settings_markup if site_component_enabled(site, 'topbar') else '',
            runtime_settings=runtime_settings,
            settings_defaults_markup=site_settings_defaults_markup(site),
            variant_selectors=variant_selectors if site_component_enabled(site, 'topbar') else '',
            locale_boot=locale_boot,
            ui_config_markup=site_ui_script_markup(site),
        )
    write_file(output_file, html)
    homepage_item = {
        'route': home_route,
        'anchor': '',
        'title': title,
        'page': t('site_home'),
        'group': '',
        'description': description,
        'text': description,
    }
    if home_search_soup is None:
        return [homepage_item]
    items = build_search_items(home_search_soup, home_route, title, description)
    for item in items:
        item['route'] = home_route
        item['page'] = t('site_home')
        item['group'] = ''
        item['description'] = description
        item['text'] = item.get('text', '')[:900]
        item.pop('url', None)
        item.pop('chapter', None)
    return items or [homepage_item]


def prepare_site_icon(icon, config_dir, out_dir):
    if not icon:
        return ''
    if is_external_url(icon):
        return icon
    source = os.path.abspath(icon if os.path.isabs(icon) else os.path.join(config_dir, icon))
    if not os.path.isfile(source):
        raise FileNotFoundError("icon not found: %s" % icon)
    destination_rel = posixpath.join('assets', os.path.basename(source))
    destination = os.path.join(out_dir, 'assets', os.path.basename(source))
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    shutil.copy2(source, destination)
    record_generated_path(destination)
    return destination_rel


def snapshot_output_tree(out_dir):
    result = {}
    if not os.path.isdir(out_dir):
        return result
    for current, _, files in os.walk(out_dir):
        for filename in files:
            absolute = os.path.join(current, filename)
            rel = os.path.relpath(absolute, out_dir).replace('\\', '/')
            stat = os.stat(absolute)
            result[rel] = (stat.st_size, stat.st_mtime_ns)
    return result


def validate_site_links(out_dir, generated_files):
    issues = []
    anchor_cache = {}

    def anchors_for(path):
        if path not in anchor_cache:
            if path.lower().endswith(('.html', '.htm')):
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        soup = BeautifulSoup(f.read(), 'html.parser')
                    anchor_cache[path] = {
                        node.get('id') for node in soup.find_all(id=True)
                    } | {
                        node.get('name') for node in soup.find_all('a', attrs={'name': True})
                    }
                except Exception:
                    anchor_cache[path] = set()
            else:
                anchor_cache[path] = set()
        return anchor_cache[path]

    for rel in sorted(generated_files):
        if not rel.lower().endswith(('.html', '.htm')):
            continue
        html_path = os.path.join(out_dir, *rel.split('/'))
        if not os.path.isfile(html_path):
            continue
        with open(html_path, 'r', encoding='utf-8') as f:
            soup = BeautifulSoup(f.read(), 'html.parser')
        for tag in soup.find_all(['a', 'img', 'script', 'link', 'source']):
            attr = 'href' if tag.name in ('a', 'link') else 'src'
            value = tag.get(attr)
            if not value or value.startswith(('#', '//')) or re.match(r'^[a-zA-Z][a-zA-Z0-9+.\-]*:', value):
                continue
            parsed = urllib.parse.urlsplit(value)
            raw_path = urllib.parse.unquote(parsed.path)
            if not raw_path:
                target_path = html_path
            elif raw_path.startswith('/'):
                target_path = os.path.abspath(os.path.join(out_dir, raw_path.lstrip('/')))
            else:
                target_path = os.path.abspath(os.path.join(os.path.dirname(html_path), raw_path))
            if os.path.isdir(target_path):
                target_path = os.path.join(target_path, 'index.html')
            if not target_path.startswith(os.path.abspath(out_dir) + os.sep) and target_path != os.path.abspath(out_dir):
                issues.append((rel, value, 'outside output directory'))
                continue
            if not os.path.exists(target_path):
                issues.append((rel, value, 'missing target'))
                continue
            if parsed.fragment and target_path.lower().endswith(('.html', '.htm')):
                fragment = urllib.parse.unquote(parsed.fragment)
                if fragment not in anchors_for(target_path):
                    issues.append((rel, value, 'missing anchor #%s' % fragment))
    return issues


def load_build_manifest(out_dir):
    path = os.path.join(out_dir, '.zufydocs-manifest.json')
    if not os.path.isfile(path):
        return set()
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        files = data.get('files') or []
        return {
            item.replace('\\', '/') for item in files
            if isinstance(item, str) and not item.startswith(('/', '..')) and '..' not in item.split('/')
        }
    except Exception:
        return set()


def clean_stale_generated_files(out_dir, previous, current):
    stale = sorted(previous - current, key=lambda value: value.count('/'), reverse=True)
    removed = 0
    for rel in stale:
        target = os.path.abspath(os.path.join(out_dir, *rel.split('/')))
        if not target.startswith(os.path.abspath(out_dir) + os.sep) or not os.path.isfile(target):
            continue
        os.remove(target)
        removed += 1
        parent = os.path.dirname(target)
        root = os.path.abspath(out_dir)
        while parent.startswith(root + os.sep):
            try:
                os.rmdir(parent)
            except OSError:
                break
            parent = os.path.dirname(parent)
    return removed


def resolved_build_settings(config, *, toc_depth=None, theme=None, lang=None, strict=None,
                            check=False, clean=None, shared_runtime=None):
    build = config.get('build') if isinstance(config.get('build'), dict) else {}
    result = {
        'toc_depth': int(toc_depth if toc_depth is not None else build.get('toc_depth', config.get('toc_depth', 3))),
        'theme': theme or build.get('theme') or config.get('theme') or 'light',
        'lang': lang or build.get('lang') or 'zh',
        'strict': bool(strict if strict is not None else (build.get('strict', False) or check)),
        'clean': bool(clean if clean is not None else build.get('clean', True)),
        'shared_runtime': bool(shared_runtime if shared_runtime is not None else build.get('shared_runtime', True)),
        'default_locale': str(build.get('default_locale') or 'en').lower(),
        'auto_locale': bool(build.get('auto_locale', True)),
    }
    if result['theme'] not in ('light', 'dark', 'auto'):
        raise ValueError("site theme must be light, dark or auto")
    if result['lang'] not in ('zh', 'en'):
        raise ValueError("build.lang must be zh or en")
    return result


def prepare_site_variants(config, config_dir, variables=None):
    variant_configs = config.get('variants')
    if not variant_configs:
        return [{
            'config': copy.deepcopy(config),
            'meta': {
                'id': 'default',
                'label': config.get('title') or 'Docs',
                'locale': config.get('locale') or '',
                'locale_label': config.get('locale_label') or '',
                'version': config.get('version') or '',
                'version_label': config.get('version_label') or config.get('version') or '',
                'route_prefix': '',
                'home_route': '',
            },
        }]
    if not isinstance(variant_configs, list):
        raise ValueError("variants must be an array")
    control_keys = {
        'id', 'label', 'locale', 'locale_label', 'version', 'version_label',
        'route_prefix', 'prefix', 'ui_lang', 'lang',
    }
    result = []
    for index, variant in enumerate(variant_configs):
        if not isinstance(variant, dict):
            raise ValueError("variants[%d] must be an object" % index)
        merged = copy.deepcopy(config)
        merged.pop('variants', None)
        for key, value in variant.items():
            if key not in control_keys:
                merged[key] = copy.deepcopy(value)
        if 'pages' in variant and 'nav' not in variant:
            merged.pop('nav', None)
        if 'nav' in variant and 'pages' not in variant:
            merged.pop('pages', None)
        prefix = normalize_site_route(variant.get('route_prefix') or variant.get('prefix') or '')
        variant_id = str(variant.get('id') or ('variant-%d' % (index + 1)))
        locale = str(variant.get('locale') or variant.get('lang') or '')
        version = str(variant.get('version') or '')
        ui_lang = str(variant.get('ui_lang') or '')
        if not ui_lang and locale:
            ui_lang = 'zh' if locale.lower().startswith('zh') else 'en'
        merged['_variant_lang'] = ui_lang
        merged['_html_lang'] = str(variant.get('lang') or merged.get('_variant_lang') or merged.get('html_lang') or '')
        result.append({
            'config': merged,
            'meta': {
                'id': variant_id,
                'label': str(variant.get('label') or locale or version or variant_id),
                'locale': locale,
                'locale_label': str(variant.get('locale_label') or locale),
                'version': version,
                'version_label': str(variant.get('version_label') or version),
                'route_prefix': prefix,
                'home_route': prefix,
            },
        })
    return result


def build_site(config_path, out_dir=None, toc_depth=None, theme=None, lang=None, strict=None,
               check=False, clean=None, shared_runtime=None, variables=None, icon=None):
    config_path = os.path.abspath(config_path)
    config_dir = os.path.dirname(config_path)
    with open(config_path, 'r', encoding='utf-8-sig') as f:
        raw_config = json.load(f)
    if not isinstance(raw_config, dict):
        raise ValueError("site configuration root must be an object")
    configured_variables = ((raw_config.get('build') or {}).get('variables') if isinstance(raw_config.get('build'), dict) else None) \
        or raw_config.get('variables') or {}
    if not isinstance(configured_variables, dict):
        raise ValueError("variables must be an object")
    variables = dict(configured_variables, **(variables or {}))
    raw_config = apply_vars_recursive(raw_config, variables)
    build = resolved_build_settings(
        raw_config, toc_depth=toc_depth, theme=theme, lang=lang, strict=strict,
        check=check, clean=clean, shared_runtime=shared_runtime,
    )
    set_lang(build['lang'])
    if out_dir is None:
        out_dir = (raw_config.get('build') or {}).get('out_dir') or raw_config.get('out_dir') \
            or os.path.join(config_dir, 'site')
    out_dir = os.path.abspath(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    global GENERATED_TRACKER
    GENERATED_TRACKER = set()
    previous_generated = load_build_manifest(out_dir)

    variants = prepare_site_variants(raw_config, config_dir, variables)
    prepared = []
    all_variant_meta = []
    for variant in variants:
        site = variant['config']
        pages, groups, source_map = load_site_model(
            site, config_dir, variables, route_prefix=variant['meta']['route_prefix']
        )
        variant['pages'] = pages
        variant['groups'] = groups
        variant['source_map'] = source_map
        variant['meta']['home_route'] = variant['meta']['route_prefix']
        variant['meta']['home_enabled'] = isinstance(site.get('home'), dict)
        variant['meta']['first_route'] = pages[0]['route']
        all_variant_meta.append(variant['meta'])
        prepared.append(variant)

    global_source_map = {}
    for variant in prepared:
        for source_key, route in variant['source_map'].items():
            global_source_map.setdefault(source_key, route)
    default_variant = next(
        (item for item in prepared if item['meta']['route_prefix'] == ''), None
    )
    locale_targets = {}
    if len(prepared) > 1:
        for variant in prepared:
            prefix = variant['meta']['route_prefix']
            locale = variant['meta'].get('locale') or ''
            if not locale:
                continue
            local_routes = {}
            if variant['meta']['home_enabled']:
                local_routes[''] = variant['meta']['home_route']
            for route in [page['route'] for page in variant['pages']]:
                local = route[len(prefix):] if prefix and route.startswith(prefix) else route
                local_routes[local] = route
            for local, full_route in local_routes.items():
                locale_targets.setdefault(local, {})[locale] = full_route
    for variant in prepared:
        variant['meta']['implicit_locale'] = variant is default_variant and len(prepared) > 1

    shared_site = raw_config
    asset_mappings = prepare_site_assets(raw_config, config_dir, out_dir)
    web_assets = prepare_custom_web_assets(raw_config, config_dir, out_dir)
    icon_value = icon or raw_config.get('icon') or ''
    if icon and not is_external_url(icon):
        icon = os.path.abspath(icon)
    icon_href = prepare_site_icon(icon_value, config_dir, out_dir)
    runtime_assets_by_lang = {}
    if build['shared_runtime']:
        variant_langs = {
            item['config'].get('_variant_lang') or build['lang'] for item in prepared
        }
        for runtime_lang in variant_langs:
            runtime_lang = runtime_lang if runtime_lang in ('zh', 'en') else build['lang']
            set_lang(runtime_lang)
            runtime_assets_by_lang[runtime_lang] = build_runtime_assets(out_dir)
        set_lang(build['lang'])

    all_search_items = []
    page_count = 0
    for variant in prepared:
        site = variant['config']
        meta = variant['meta']
        variant_ui_lang = site.get('_variant_lang') or build['lang']
        if variant_ui_lang not in ('zh', 'en'):
            variant_ui_lang = 'en' if str(site.get('_html_lang') or '').lower().startswith('en') else 'zh'
        set_lang(variant_ui_lang)
        runtime_assets = runtime_assets_by_lang.get(variant_ui_lang)
        site_theme = theme or site.get('theme') or build['theme']
        site['layout'] = str(site.get('layout') or ('custom' if (site.get('templates') or {}) else 'docs')).lower()
        site['_home_route'] = meta['home_route']
        site['_route_prefix'] = meta['route_prefix']
        site['_variants'] = all_variant_meta
        site['_variant_meta'] = meta
        site['_global_source_map'] = global_source_map
        site['_locale_targets'] = locale_targets
        site['_default_locale'] = build['default_locale']
        site['_auto_locale'] = build['auto_locale']
        site['_html_lang'] = site.get('_html_lang') or t('html_lang')
        pages = variant['pages']
        groups = variant['groups']
        page_routes = {page['route'] for page in pages}
        search_meta_path = 'search/meta-pending.js' if site_component_enabled(site, 'search') else ''
        full_source = site_full_source_config(site)
        if full_source['enabled']:
            write_file(
                os.path.join(out_dir, *full_source['path'].split('/')),
                build_full_source_text(site, pages),
            )
        if meta['home_enabled']:
            all_search_items.extend(render_site_home(
                site, config_dir, pages, groups, page_routes, out_dir, site_theme, icon_href,
                variant['source_map'], asset_mappings, web_assets, build['toc_depth'],
                runtime_assets, search_meta_path, meta['home_route'],
            ))
            page_count += 1
        for index, page in enumerate(pages):
            items, _ = render_site_document(
                page, pages, index, site, groups, page_routes, variant['source_map'],
                asset_mappings, config_dir, out_dir, site_theme, build['toc_depth'], icon_href,
                web_assets, meta['home_enabled'], runtime_assets, search_meta_path,
            )
            all_search_items.extend(items)
            page_count += 1
    # Build one combined search index after all language/version variants are rendered.
    search_needed = any(site_component_enabled(item['config'], 'search') for item in prepared)
    if search_needed:
        search_meta_path = build_search_assets(out_dir, all_search_items, raw_config)
        # Variant pages need the final content-addressed metadata path.
        meta_stub = search_meta_path
        for variant in prepared:
            site = variant['config']
            if not site_component_enabled(site, 'search'):
                continue
            variant_ui_lang = site.get('_variant_lang') or build['lang']
            if variant_ui_lang not in ('zh', 'en'):
                variant_ui_lang = 'en' if str(site.get('_html_lang') or '').lower().startswith('en') else 'zh'
            set_lang(variant_ui_lang)
            runtime_assets = runtime_assets_by_lang.get(variant_ui_lang)
            pages = variant['pages']
            meta = variant['meta']
            page_routes = {page['route'] for page in pages}
            site_theme = theme or site.get('theme') or build['theme']
            site['_home_route'] = meta['home_route']
            site['_route_prefix'] = meta['route_prefix']
            site['_variants'] = all_variant_meta
            site['_variant_meta'] = meta
            site['_global_source_map'] = global_source_map
            site['_locale_targets'] = locale_targets
            site['_default_locale'] = build['default_locale']
            site['_auto_locale'] = build['auto_locale']
            site['_html_lang'] = site.get('_html_lang') or t('html_lang')
            if meta['home_enabled']:
                render_site_home(
                    site, config_dir, pages, variant['groups'], page_routes, out_dir,
                    site_theme, icon_href, variant['source_map'], asset_mappings, web_assets,
                    build['toc_depth'], runtime_assets, meta_stub, meta['home_route'],
                )
            for index, page in enumerate(pages):
                render_site_document(
                    page, pages, index, site, variant['groups'], page_routes,
                    variant['source_map'], asset_mappings, config_dir, out_dir,
                    site_theme, build['toc_depth'], icon_href, web_assets,
                    meta['home_enabled'], runtime_assets, meta_stub,
                )
    # GitHub Pages runs Jekyll by default; this output is already complete static HTML.
    write_file(os.path.join(out_dir, '.nojekyll'), '')
    generated = {
        os.path.relpath(path, out_dir).replace('\\', '/')
        for path in GENERATED_TRACKER
        if os.path.exists(path) and os.path.abspath(path) != os.path.abspath(os.path.join(out_dir, '.zufydocs-manifest.json'))
    }
    removed = 0
    if build['clean']:
        removed = clean_stale_generated_files(out_dir, previous_generated, generated)
        legacy_search_bundle = os.path.join(out_dir, 'search-index.js')
        if os.path.isfile(legacy_search_bundle) and 'search-index.js' not in generated:
            os.remove(legacy_search_bundle)
            removed += 1
        if removed:
            print(t('site_clean_removed', n=removed))
    issues = validate_site_links(out_dir, generated)
    if issues:
        for source, value, reason in issues:
            print("link check: %s -> %s (%s)" % (source, value, reason), file=sys.stderr)
        print(t('site_validate_failed', n=len(issues)), file=sys.stderr)
        if build['strict']:
            GENERATED_TRACKER = None
            raise ValueError(t('site_validate_failed', n=len(issues)))
    write_file(
        os.path.join(out_dir, '.zufydocs-manifest.json'),
        json.dumps({'version': 1, 'files': sorted(generated)}, ensure_ascii=False, indent=2),
    )
    set_lang(build['lang'])
    GENERATED_TRACKER = None
    print(t('site_done', n=page_count, out=out_dir))
    return out_dir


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
        description='Markdown转HTML工具 - 代码高亮、自定义区块、章节分页与多页文档站构建',
        epilog='示例: python zufydocs.py input.md output.html  |  '
               'python zufydocs.py --site site.json --outdir dist')
    parser.add_argument('input', nargs='?', help='输入 Markdown 文件或目录')
    parser.add_argument('output', nargs='?', help='输出 HTML 文件（目录模式可用 --outdir）')
    parser.add_argument('--site', metavar='SITE_JSON',
                        help='从 JSON 清单构建可组合的多页文档站；布局、部件和模板由调用者选择')
    parser.add_argument('--toc-depth', type=int, default=None,
                        help='大纲提取层级；普通模式默认 3，站点模式优先读取 build.toc_depth')
    parser.add_argument('--theme', choices=['light', 'dark', 'auto'], default=None,
                        help='默认主题；普通模式默认 light，站点模式优先读取配置')
    parser.add_argument('--lang', choices=['zh', 'en'], default=None,
                        help='界面语言 / UI language；普通模式默认 zh，站点模式读取 build.lang')
    parser.add_argument('--strict', action=argparse.BooleanOptionalAction, default=None,
                        help='严格校验本地链接、资源和锚点，发现问题时构建失败')
    parser.add_argument('--check', action='store_true',
                        help='构建并执行严格静态检查（等同 --strict）')
    parser.add_argument('--clean', action=argparse.BooleanOptionalAction, default=None,
                        help='清理上次构建清单中已不再生成的旧文件')
    parser.add_argument('--shared-runtime', action=argparse.BooleanOptionalAction, default=None,
                        help='将站点公共 CSS/JS 输出为带内容哈希的共享文件')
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

    set_lang(args.lang or 'zh')

    if args.site:
        site_output = args.outdir or args.output
        try:
            build_site(args.site, out_dir=site_output, toc_depth=args.toc_depth,
                       theme=args.theme, lang=args.lang, strict=args.strict, check=args.check,
                       clean=args.clean, shared_runtime=args.shared_runtime,
                       variables=variables, icon=args.icon)
        except Exception as e:
            print(t('site_error', e=e), file=sys.stderr)
            sys.exit(1)
        return

    input_file = args.input
    output_file = args.output
    if not input_file:
        print(t('prompt_input'))
        print("用法: python zufydocs.py [输入文件] [输出文件]")
        input_file = input("输入文件路径(如: input.md): ").strip()
        output_file = input("输出文件路径(如: output.html): ").strip()

    if not os.path.exists(input_file):
        print(t('err_no_input', f=input_file))
        sys.exit(1)

    theme = args.theme or 'light'   # 'auto' 透传：由页面 JS 按系统偏好处理
    normal_toc_depth = args.toc_depth if args.toc_depth is not None else 3
    normal_lang = args.lang or 'zh'
    if args.all or os.path.isdir(input_file):
        out_dir = args.outdir or (output_file if output_file and not output_file.lower().endswith('.html') else None)
        convert_all(input_file, out_dir=out_dir, toc_depth=normal_toc_depth, theme=theme,
                    lang=normal_lang, variables=variables, icon=args.icon)
    else:
        if not output_file:
            output_file = os.path.splitext(input_file)[0] + '.html'
        convert_file(input_file, output_file, toc_depth=normal_toc_depth, theme=theme,
                     lang=normal_lang, variables=variables, icon=args.icon)


if __name__ == "__main__":
    main()
