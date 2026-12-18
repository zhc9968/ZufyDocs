# mdapi2html

> 一个单文件的 Markdown → HTML 转换器，专为 API 文档和项目说明设计。

> 语言：**简体中文** · [English](README.en.md)

把 `.md` 变成一套漂亮、可交互、能互相跳转的 HTML 文档：自动生成侧边大纲、支持深浅主题切换、代码高亮一键复制，**可以按章节拆分成多页**，并且文档之间的链接会自动从 `.md` 改写为 `.html`。

**在线文档（推荐阅读）：** <https://zhc9968.github.io/md2html/>

- API 与配置参考：[中文](docs/API.md) · [English](docs/API.en.md)（在线：<https://zhc9968.github.io/md2html/api/>）

- 仓库：GitHub <https://github.com/zhc9968/md2html> · Gitee <https://gitee.com/zhc9968/md2html>
- 许可证：MIT

## 特性

- **自动大纲（本页总览）**：自动提取 `h1`–`h3` 标题生成侧边目录，**按标题层级缩进**，随页面滚动**高亮当前章节并自动滚动到可见位置**，点击平滑跳转；每一级都**可单独折叠**，折叠状态会被记住。窄屏时自动折叠，给正文让位。
- **章节化（多页文档）**：用一个指令 `###chapter:` 就能把一篇长文拆成多个章节页，自动生成索引页、章节预览卡片、侧边章节列表，以及**上一章 / 下一章跳转框**。
- **可组合的多页文档工具**：`--site site.json` 只规定页面、路由和资源的数据模型；布局预设、每个部件、首页内容和 HTML 模板都由调用者选择。内置 `docs` 预设沿用原有蓝色主题、字体与代码块样式，也可完全换成调用者自己的模板和 CSS/JS。
- **主题切换**：右上角一键在**浅色 / 深色**之间切换，选择会写入 `localStorage`，下次打开保持；未选择时跟随系统 `prefers-color-scheme`。
- **兼容文件跳转**：文档里写 `[看这里](api.md#某个小节)`，转换后会自动变成 `api.html#某个小节`。配合 `--all` 可以把整个目录一次性转成可互相跳转的 HTML 站点。
- **代码高亮 + 复制**：基于 Pygments；每个代码块右上角有「复制」按钮，悬停时**放大高亮**，点击后提示「已复制」。
- **阅读辅助（面向 AI）**：每个页面 / 章节顶部都有一个可折叠的「阅读辅助」框，展开即可查看**本页原始 Markdown 源码**；同时页面顶部内嵌一段**对 AI 智能体的隐藏提示**，引导 AI 直接读取该原始内容，用更低的噪声快速理解内容。
- **顶部统一搜索**：所有页共享一个搜索框，自动生成 `<文档名>.search.json` 索引，跨章节按标题/正文搜索；结果直达对应章节锚点。
- **完整 Markdown 入口**：章节化文档的索引页提供“查看完整 Markdown”，同时把源文件复制为 `<文档名>.md`，可直接阅读/下载完整原文。
- **中英文模式**：`--lang zh|en` 切换界面文案（目录、章节、本页总览、上一章/下一章、复制等）。

## 安装依赖

```bash
pip install markdown pygments beautifulsoup4
```

## 快速开始

转换单个文件：

```bash
python mdapi2html.py input.md output.html
```

输出的 `output.html` 已包含内联的 CSS / JS，**无需任何外部资源**，直接双击或丢到静态服务器即可。

## 章节化文档

在一篇 Markdown 里用下面的指令划分章节（一行一个，忽略代码块内的同名内容）：

```markdown
# 我的文档

这里是前言，会显示在索引页顶部。

###chapter: 第一章名称 | 一句话简介
## 小节 A
正文……

###chapter: 第二章名称 | 另一句简介
## 小节 B
正文……
```

执行 `python mdapi2html.py guide.md guide.html` 会生成：

```text
guide.html       # 索引页：前言 + 章节预览卡片
guide.1.html     # 第 1 章
guide.2.html     # 第 2 章
...
```

每个章节页都带：面包屑、页头（序号/名称/简介）、左侧章节列表、本页大纲、底部上一章/下一章跳转框。

## 命令行参数

| 参数 | 说明 |
| --- | --- |
| `input` | 输入 Markdown 文件，或目录（目录等价于 `--all`） |
| `output` | 输出 HTML 文件 |
| `--toc-depth N` | 大纲提取层级，默认 `3`（即 h1–h3） |
| `--theme light\|dark\|auto` | 默认主题，默认 `light` |
| `--lang zh\|en` | 界面文案语言，默认 `zh` |
| `--all` | 批量转换目录下所有 `.md` / `.markdown` |
| `--outdir DIR` | 批量模式下的输出目录（保持相对目录结构） |
| `--site SITE_JSON` | 从 JSON 清单构建完整多页文档站；可与 `--outdir` 搭配 |

## 批量转换：生成可互相跳转的文档站点

```text
docs/
├── README.md        # 里面写着 [API 文档](api.md)
└── api.md
```

```bash
python mdapi2html.py --all docs/ --outdir site/
```

所有指向 `api.md` 的链接都会被改写成 `api.html`，带锚点的 `api.md#标题` 也会保留锚点。

## 多页文档站模式

`--all` 适合批量转换若干独立单页。`--site` 的职责是读取调用者提供的页面、路由、资源和可选布局，不会要求 API 文档必须长成某个固定样子：

```bash
python mdapi2html.py --site site.json --outdir dist/
```

清单示例：

```json
{
  "title": "My Product",
  "description": "产品文档",
  "version": "v1.0",
  "build": {
    "theme": "light",
    "lang": "zh",
    "toc_depth": 3,
    "strict": true,
    "clean": true,
    "shared_runtime": true,
    "search": {
      "shard_size": 120,
      "prefix": true,
      "weights": { "title": 10, "page": 4, "group": 2, "text": 1 }
    }
  },
  "settings": {
    "reading_aid": false,
    "code_wrap": false,
    "motion": true
  },
  "markdown": {
    "extensions": ["footnotes", "def_list", "attr_list"]
  },
  "repo_url": "https://github.com/example/project",
  "layout": "docs",
  "components": {
    "sidebar": true,
    "topbar": true,
    "search": true,
    "toc": true,
    "reading_aid": false,
    "page_navigation": true
  },
  "assets": [
    { "source": "images", "dest": "images" }
  ],
  "home": {
    "eyebrow": "DOCS / C++20",
    "title": "第一行标题\n第二行标题",
    "description": "首页简介。",
    "primary_label": "快速开始",
    "primary_href": "guide/start/",
    "sample": {
      "title": "hello.cpp",
      "language": "cpp",
      "source": "examples/hello.cpp",
      "note": "完整示例"
    }
  },
  "nav": [
    {
      "title": "开始使用",
      "description": "先了解基本概念。",
      "items": [
        {
          "title": "快速开始",
          "description": "一分钟完成第一个示例。",
          "source": "docs/start.md",
          "route": "guide/start/"
        }
      ]
    },
    {
      "title": "API 参考",
      "items": [
        {
          "title": "API",
          "source": "docs/api.md",
          "route": "api/",
          "split_chapters": true
        }
      ]
    }
  ]
}
```

清单中的路径都相对于 `site.json` 所在目录。每个页面输出到 `route/index.html`，同时复制一份 `index.md` 作为复制/下载入口；`split_chapters: true` 会复用 `###chapter:` 指令，把总览输出到基础路由，并将各章输出到指定 slug 或 `1/`、`2/` 等子路由。章节指令的第三段是可选 slug：`###chapter: 名称 | 简介 | custom-slug`。`assets` 中的目录会原样复制，Markdown 内指向清单页面的 `.md` 链接也会改写到对应路由。搜索索引按 `build.search.shard_size` 分片，页面首次搜索时才加载，并按字段权重与前缀匹配排序；同时保留合并版 `search.json`。

文档不需要分组时，可省略 `nav`，直接提供 `"pages": [...]`；生成器会把它当作一份平铺页面清单，而不是强迫调用者先设计分组。

导航项可以有任意深度的 `children`；只写 `children` 的节点会作为侧栏分组标题，不强行生成页面。`build` 中的设置都可由配置文件提供，命令行参数只有在显式传入时才覆盖：`theme`、`lang`、`toc_depth`、`out_dir`、`variables`、`strict`、`clean`、`shared_runtime`。`markdown.extensions` / `markdown.configs` 直接传给 Python-Markdown，`tables` 始终保留。`clean` 依据 `.md2html-manifest.json` 只清理上次由生成器创建、本次不再产生的文件；`strict` 或 `--check` 会检查生成的 HTML 中所有本地链接、资源与锚点，发现问题即失败。

页面级布局参数放在 `ui.layout` 与 `ui.spacing`：侧栏宽度范围、顶栏高度、画布/正文最大宽度、页内目录宽度和折叠宽度、主区域及文档/首页四周间距都可由调用者设置。列表行高、指示器、圆角、颜色、控件尺寸与动画属于内置的 ZufyUI 风格，不混入页面布局配置。

`settings` 保存站点默认交互设置。辅助阅读默认关闭，但页面仍保留安全的隐藏节点；开启后会在每页显示，且选择保存在当前浏览器。设置面板当前可切换阅读辅助、代码自动换行和界面动画。`build.shared_runtime` 默认开启，公共 CSS/JS 会输出到 `assets/md2html/runtime-<hash>.css|js`，避免每一页重复内嵌。

`layout: "docs"` 只是可选的布局预设。`components` 可逐项选择 `sidebar`、`topbar`、`search`、`theme`、`settings`、`variant_switcher`、`toc`、`reading_aid`、`page_actions`、`page_navigation`、`footer`、`back_to_top`；未指定的组件保持该预设的默认值。不提供 `home` 时不会擅自生成首页；若需要完全自定义首页内容，可写 `"home": { "source": "docs/home.md" }`，它会按普通 Markdown 转换，而不是套 Hero 模板。

多语言和版本文档通过 `variants` 建模，每个 variant 可覆盖 `title`、`home`、`nav` / `pages`、`lang` 与 `ui_lang`，并输出到自己的 `prefix`：

```json
{
  "variants": [
    { "id": "zh-v1", "locale": "zh", "locale_label": "简体中文", "version": "v1", "version_label": "v1", "prefix": "v1/zh/", "lang": "zh-CN" },
    { "id": "en-v1", "locale": "en", "locale_label": "English", "version": "v1", "version_label": "v1", "prefix": "v1/en/", "lang": "en", "ui_lang": "en" },
    { "id": "zh-v2", "locale": "zh", "locale_label": "简体中文", "version": "v2", "version_label": "v2", "prefix": "v2/zh/", "lang": "zh-CN" }
  ]
}
```

有多个语言或版本时，顶栏会生成对应选择器；搜索索引会把全部 variant 合并进去，而上一篇/下一篇只在当前 variant 内流转。

要完全接管 HTML 结构，将 `layout` 设为 `"custom"`，并在 `templates` 中指定调用者自己的页面模板（以及启用首页时的首页模板）：

```json
{
  "layout": "custom",
  "templates": {
    "page": "templates/page.html",
    "home": "templates/home.html"
  },
  "styles": ["theme/custom.css"],
  "scripts": ["theme/custom.js"]
}
```

模板按字面替换双花括号占位符，页面模板可使用：`TITLE`、`PAGE_TITLE`、`DESCRIPTION`、`ROOT`、`ROUTE`、`SIDEBAR`、`TOPBAR`、`CONTENT`、`PREVNEXT`、`TOC`、`RAW_SOURCE`、`FOOTER`、`STYLES`、`SCRIPTS`（以及对应的 `EXTRA_STYLES`、`EXTRA_SCRIPTS`、`SEARCH_SCRIPT`）。首页模板使用 `HOME_CONTENT`。模板不写某个占位符，就不会把该部件塞进页面；`STYLES` / `SCRIPTS` 也可省略，完全使用自己的资源。`styles` 与 `scripts` 会复制到输出目录，并使用相对页面根目录的路径。

## 自定义区块

除标准 Markdown 外，还支持几种语义化区块（用 `###block_*_start` / `###block_*_end` 包裹）：

- `green` / `orange` / `red`：带左侧色条的提示 / 警告 / 危险区块；
- `list` + `item`：自动排成响应式网格的**特性卡片**；
- `ul`：渲染成简洁的无序列表。

示例：

```markdown
###block_green_start
绿色提示：一段成功的说明。
###block_green_end
```

## 工作原理

1. 先按 `###chapter:` 指令把文档切分为前言与各章节（忽略代码块内的同名行）；
2. 每个片段内：先高亮围栏代码块并替换为占位符；
3. 处理自定义区块（可嵌套），内部内容递归转换；
4. 用 Python-Markdown 转换剩余 Markdown；
5. 用 BeautifulSoup 给标题加锚点、生成大纲树、改写 `.md` 链接；
6. 套用内置 HTML 模板（内联 CSS/JS），章节模式下额外生成索引页与章节页。

## 项目结构

```text
md2html/
├── mdapi2html.py     # 主程序（单文件）
├── README.md         # 本文件（中文）
├── README.en.md      # 英文说明
├── README.html       # 由本工具生成的文档（中文）
├── README.en.html    # 由本工具生成的文档（英文）
├── docs/             # API 与配置参考（中英双语）
├── docs-site/        # 当前在线文档站的站点配置与示例
├── tests/            # 站点构建与兼容性回归测试
└── LICENSE           # MIT
```

## 许可证

本项目采用 **MIT** 许可证，详见 [LICENSE](LICENSE)。
