# ZufyDocs 完整文档

> 单文件 Markdown 转 HTML 与多页静态文档站生成器。

---

# ZufyDocs

> 一个单文件的 Markdown → HTML 转换器，专为 API 文档和项目说明设计。

> 语言：**简体中文** · [English](README.en.md)

把 `.md` 变成一套漂亮、可交互、能互相跳转的 HTML 文档：自动生成侧边大纲、支持深浅主题切换、代码高亮一键复制，**可以按章节拆分成多页**，并且文档之间的链接会自动从 `.md` 改写为 `.html`。

**在线文档（推荐阅读）：** <https://zhc9968.github.io/ZufyDocs/>

- API 与配置参考：[中文](docs/API.md) · [English](docs/API.en.md)（在线：<https://zhc9968.github.io/ZufyDocs/api/>）

- 仓库：GitHub <https://github.com/zhc9968/ZufyDocs> · Gitee <https://gitee.com/zhc9968/ZufyDocs>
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
python zufydocs.py input.md output.html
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

执行 `python zufydocs.py guide.md guide.html` 会生成：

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
python zufydocs.py --all docs/ --outdir site/
```

所有指向 `api.md` 的链接都会被改写成 `api.html`，带锚点的 `api.md#标题` 也会保留锚点。

## 多页文档站模式

`--all` 适合批量转换若干独立单页。`--site` 的职责是读取调用者提供的页面、路由、资源和可选布局，不会要求 API 文档必须长成某个固定样子：

```bash
python zufydocs.py --site site.json --outdir dist/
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

导航项可以有任意深度的 `children`；只写 `children` 的节点会作为侧栏分组标题，不强行生成页面。`build` 中的设置都可由配置文件提供，命令行参数只有在显式传入时才覆盖：`theme`、`lang`、`toc_depth`、`out_dir`、`variables`、`strict`、`clean`、`shared_runtime`。`markdown.extensions` / `markdown.configs` 直接传给 Python-Markdown，`tables` 始终保留。`clean` 依据 `.zufydocs-manifest.json` 只清理上次由生成器创建、本次不再产生的文件；`strict` 或 `--check` 会检查生成的 HTML 中所有本地链接、资源与锚点，发现问题即失败。

页面级布局参数放在 `ui.layout` 与 `ui.spacing`：侧栏宽度范围、顶栏高度、画布/正文最大宽度、页内目录宽度和折叠宽度、主区域及文档/首页四周间距都可由调用者设置。列表行高、指示器、圆角、颜色、控件尺寸与动画属于内置的 ZufyUI 风格，不混入页面布局配置。

`settings` 保存站点默认交互设置。辅助阅读默认关闭，但页面仍保留安全的隐藏节点；开启后会在每页显示，且选择保存在当前浏览器。设置面板当前可切换阅读辅助、代码自动换行和界面动画。`build.shared_runtime` 默认开启，公共 CSS/JS 会输出到 `assets/zufydocs/runtime-<hash>.css|js`，避免每一页重复内嵌。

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
ZufyDocs/
├── zufydocs.py     # 主程序（单文件）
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

---

# 快速开始

`zufydocs.py` 有两种入口：直接转换 Markdown，或者读取 JSON 清单构建完整静态站。先选最小路径，再按需要启用章节、主题、搜索和模板。

## 安装依赖

```bash
pip install markdown pygments beautifulsoup4
```

转换器本身只有 `zufydocs.py` 一个 Python 文件，生成结果不依赖 Python 运行环境。

## 转换一个文件

```bash
python zufydocs.py input.md output.html
```

输出 HTML 内联 CSS、JavaScript 与高亮样式，可以直接双击打开。写法 `[API](api.md#类型)` 会自动改写成 `api.html#类型`。

## 拆分一篇长文档

在标题之间插入章节指令：

```markdown
# 项目文档

###chapter: 开始 | 安装与第一个示例 | start
## 安装

###chapter: 配置 | 所有字段说明 | configuration
## 字段
```

```bash
python zufydocs.py manual.md manual.html
```

生成 `manual.html` 索引页和 `manual.start.html`、`manual.configuration.html` 等章节页。第三段 slug 省略时使用 `1`、`2`。

## 构建完整站点

准备 `site.json`：

```json
{
  "title": "My Docs",
  "nav": [
    {
      "title": "开始",
      "items": [
        { "title": "安装", "source": "docs/install.md", "route": "guide/install/" }
      ]
    }
  ]
}
```

执行：

```bash
python zufydocs.py --site site.json --outdir dist --check
```

每个路由生成 `route/index.html` 和原始 Markdown 副本。站点模式默认生成共享哈希 CSS/JS、分片搜索和构建清单。

---

# 命令行与 Python 入口

## 命令行形式

```text
python zufydocs.py input.md output.html [options]
python zufydocs.py --site site.json --outdir dist/ [options]
```

## 转换参数

| 参数 | 作用 | 默认值 |
| --- | --- | --- |
| `input` | Markdown 文件或目录 | 无 |
| `output` | HTML 或目录输出位置 | 与输入同名 |
| `--all` | 批量转换目录 | 关闭 |
| `--outdir DIR` | 批量或站点输出目录 | 配置或当前目录 |
| `--toc-depth N` | 页内目录深度 | `3` |
| `--theme` | `light`、`dark`、`auto` | 普通模式 `light` |
| `--lang` | 界面语言 `zh` / `en` | 普通模式 `zh` |
| `--var KEY=VALUE` | 替换 Markdown 和配置占位符 | 可重复 |
| `--icon PATH` | favicon 文件或 URL | 无 |

## 站点参数

`--site` 选择 JSON 配置。`--check` 等价于严格检查；`--strict` / `--no-strict`、`--clean` / `--no-clean`、`--shared-runtime` / `--no-shared-runtime` 用于覆盖配置文件。

命令行中最容易混淆的优先级是：

1. 显式命令行值
2. `site.json` 的 `build`
3. 生成器默认值

## 返回状态

普通转换遇到读写或 Markdown 扩展错误会抛出异常，命令行返回非零。站点模式先完成输出，再检查本地 `href`、`src` 和 HTML 锚点；出现问题时打印文件与目标，严格模式下返回非零。

## Python 调用

```python
import zufydocs

ZufyDocs.convert_file(
    "guide.md",
    "guide.html",
    toc_depth=3,
    theme="light",
    lang="zh",
    variables={"VERSION": "1.0"},
)

zufydocs.build_site(
    "docs-site/site.json",
    out_dir="_site",
    check=True,
)
```

批量入口是 `convert_all(input_dir, out_dir, ...)`。这三个函数与命令行共享转换和构建逻辑。

---

# 配置结构总览

站点清单是 UTF-8 JSON。所有相对路径以 `site.json` 所在目录为基准。

## 顶层字段

| 字段 | 类型 | 用途 |
| --- | --- | --- |
| `title` / `description` | string | 站点名、默认描述 |
| `version` | string | 顶栏版本徽标与首页链接 |
| `layout` | string | `docs` 预设或 `custom` |
| `build` | object | 构建、搜索、检查与清理 |
| `settings` | object | 浏览器端设置默认值 |
| `markdown` | object | Python-Markdown 扩展 |
| `ui` | object | 页面布局、边距和栏宽 |
| `full_source` | object | 完整 Markdown 文件及侧栏入口 |
| `components` | object | `docs` 预设的组件开关 |
| `assets` | array | 静态资源复制映射 |
| `styles` / `scripts` | array | 调用者 CSS / JS |
| `templates` | object | 自定义页面与首页模板 |
| `home` | object | 首页内容；省略则不生成首页 |
| `nav` / `pages` | array | 分组导航或平铺页面 |
| `variants` | array | 语言、版本或独立子站 |

## 占位符变量

任何配置字符串都可以写 `{{KEY}}`：

```json
{
  "version": "v{{VERSION}}",
  "title": "{{PRODUCT}} Docs"
}
```

通过 `build.variables` 或 `--var KEY=VALUE` 提供值。Markdown 内容应用同一套变量。配置先替换变量，再解析路径和源文件。

## 资源映射

`assets` 的每一项可以是字符串或对象：

```json
{
  "assets": [
    "images",
    { "source": "diagrams", "dest": "pictures/diagrams" },
    { "source": "LICENSE", "dest": "LICENSE" }
  ]
}
```

目录会递归复制。Markdown 中以源文件位置解析得到的本地资源，只要位于某个已声明源目录内，就会被改写到对应输出位置。

## 网站图标

`icon` 接受本地文件或 URL。本地文件会复制到输出的 `assets/`，每个页面再按自身目录深度写入正确的相对 `<link rel="icon">`。命令行 `--icon PATH` 可覆盖配置值；SVG、PNG 和 ICO 均可使用。

## 页面布局 `ui`

`ui.layout` 设置侧栏默认/最小/最大宽度、顶栏高度、画布最大宽度、正文最大宽度、页内目录宽度和折叠宽度。`ui.spacing` 设置主区域内边距、文档区上/下/两侧间距、两栏间距以及首页 Hero/分组区外边距。这些值由生成器写入 CSS 自定义属性，浏览器拖动侧栏时也读取同一个配置。

列表行高、指示器、控件圆角、按钮尺寸、颜色和动画时长属于 ZufyUI 视觉语言，保留在生成器内置样式中，不作为页面布局配置暴露。

## 完整文档源码

`full_source.enabled` 默认为 `true`，按导航顺序把当前 variant 的全部页面合并为 `full_source.path`（默认 `source.md`）。侧栏左下角把版本压到左半边、版本号靠右，右半边显示 `full_source.label` 或默认“文档源码”按钮；点击直接打开纯 Markdown。`full_source.href` 可覆盖跳转目标，Markdown 中的 `###source_button: 自定义文字` 与该默认按钮共用同一目标。

## 最小站点

只提供标题和一个页面也能构建：

```json
{
  "title": "Docs",
  "pages": [
    { "title": "Intro", "source": "intro.md", "route": "intro/" }
  ]
}
```

没有 `home` 时不会创建根 `index.html`；没有 `variants` 时按单站点处理。

---

# 构建、设置与搜索

## `build` 构建字段

| 字段 | 默认 | 含义 |
| --- | --- | --- |
| `out_dir` | `site/` | 未传 `--outdir` 时的输出 |
| `theme` | `light` | 默认主题 |
| `lang` | `zh` | 默认界面语言 |
| `toc_depth` | `3` | 标题进入页内目录的深度 |
| `strict` | `false` | 严格引用检查 |
| `clean` | `true` | 清理旧生成文件 |
| `shared_runtime` | `true` | 输出共享哈希 CSS/JS |
| `variables` | `{}` | 配置与 Markdown 变量 |
| `default_locale` | `en` | 浏览器语言没有对应 variant 时使用的回退语言 |
| `auto_locale` | `true` | 默认入口按浏览器语言自动跳转到匹配 variant |

## 搜索配置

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

`shard_size` 是每片索引的条目数。打开搜索框时先显示“正在更新搜索索引”，再读取最新 manifest 并与 `localStorage` 中按版本和分片路径保存的缓存比较；版本一致时直接读取本地分片，否则只下载缺失分片并清理旧版本。加载完成后按当前输入自动刷新结果或恢复提示，不再要求再次输入。评分分别计算标题、页面名、分组、摘要和正文，`prefix` 控制词首命中是否额外加分。

## 浏览器设置

```json
{
  "settings": {
    "reading_aid": false,
    "code_wrap": false,
    "motion": true
  }
}
```

阅读辅助默认关闭。页面中仍会生成隐藏节点，用户从右上角设置打开后即时显示，并写入 `localStorage`。代码换行和动效开关使用相同的持久化机制。

设置面板存在的前提是 `components.settings` 未关闭；阅读辅助节点由 `components.reading_aid` 决定是否生成。

## 组件开关

`components` 只作用于内置 `docs` 预设。可关闭 `sidebar`、`topbar`、`search`、`theme`、`settings`、`variant_switcher`、`toc`、`reading_aid`、`page_actions`、`page_navigation`、`footer`、`back_to_top`。未写的字段保持默认开启。

`auto_locale` 只作用于没有显式语言前缀的默认 variant。页面会依次检查用户保存的语言、`navigator.languages`、`default_locale`，并导航到同一内容路由的目标语言；直接打开 `/en/` 等显式前缀不会再次跳转。

---

# 页面、导航与首页

## 分组导航

```json
{
  "nav": [
    {
      "title": "开始使用",
      "description": "给首页卡片和无障碍导航使用",
      "items": [
        {
          "title": "安装",
          "description": "准备依赖",
          "source": "docs/install.md",
          "route": "guide/install/"
        }
      ]
    }
  ]
}
```

`source` 指向 Markdown，`route` 必须以目录形式输出。页面写出到 `route/index.html`，同目录的 `index.md` 用于复制与下载。

## 递归子节点

```json
{
  "title": "指南",
  "children": [
    { "title": "安装", "source": "install.md", "route": "guide/install/" },
    {
      "title": "高级",
      "children": [
        { "title": "模板", "source": "templates.md", "route": "guide/templates/" }
      ]
    }
  ]
}
```

只有 `children` 的节点充当侧栏标题，不创建页面。外部链接节点写 `href`；它也可以拥有子节点。

## 章节拆分

页面写 `"split_chapters": true` 后，`###chapter:` 将总览放到基础路由，各章放到下级路由：

```json
{ "title": "API", "source": "api.md", "route": "api/", "split_chapters": true }
```

章节 slug 来自指令第三段。未写 slug 时使用数字。总览页、章节页以及显式 `children` 会一起加入导航和上一篇/下一篇顺序。

## 平铺页面

没有分类时使用 `pages`：

```json
{
  "pages": [
    { "title": "第一章", "source": "one.md", "route": "one/" },
    { "title": "第二章", "source": "two.md", "route": "two/" }
  ]
}
```

## 首页

Hero 首页由 `eyebrow`、`title`、`description`、主次按钮、`sample`、`paths` 和 `links` 组成。`title` 中的 `\n` 会强制换行。`primary_href` 指向普通页面路由时，会自动应用当前 variant 的路径前缀。

首页也可以是任意 Markdown：

```json
{ "home": { "source": "docs/home.md" } }
```

此时不会套 Hero 结构，Markdown 的标题、段落、代码和链接都直接进入首页内容流。

---

# 多语言、版本与模板

## Variant 模型

一个 variant 是一套独立的源文件、导航与路由前缀：

```json
{
  "variants": [
    {
      "id": "zh-v2",
      "locale": "zh",
      "locale_label": "简体中文",
      "version": "v2",
      "version_label": "v2",
      "prefix": "v2/zh/",
      "lang": "zh-CN",
      "ui_lang": "zh",
      "title": "产品文档",
      "nav": []
    }
  ]
}
```

`prefix` 同时是 variant 首页路由。`lang` 写入 `<html lang>`，`ui_lang` 选择 `zh` / `en` 界面文案。Variant 可以覆盖标题、简介、主题、首页、`nav` 或 `pages`。

顶栏为 `locale` 生成带国旗的语言菜单，为 `version` 生成版本选择器。切换语言时优先保持版本不变，并跳到同一内容路由；选择结果写入 `localStorage`，之后不会再被浏览器语言覆盖。不同 variant 的页面通过源文件映射互相改写链接。

## Variant 与搜索

搜索索引在所有 variant 完成后统一生成，因此结果可跨语言和版本。上一篇/下一篇只在加载当前 variant 的页面列表时生成。

## 自定义页面模板

```json
{
  "layout": "custom",
  "templates": {
    "page": "templates/page.html",
    "home": "templates/home.html"
  },
  "styles": ["theme/site.css"],
  "scripts": ["theme/site.js"]
}
```

模板使用字面 `{{TOKEN}}`：

| 类别 | 占位符 |
| --- | --- |
| 文档 | `TITLE`、`DESCRIPTION`、`HTML_LANG`、`THEME`、`ICON` |
| 路由与资源 | `ROOT`、`ROUTE`、`STYLES`、`SCRIPTS`、`EXTRA_STYLES`、`EXTRA_SCRIPTS` |
| 预设部件 | `SIDEBAR`、`TOPBAR`、`BREADCRUMB`、`SETTINGS`、`CONTENT`、`PREVNEXT`、`TOC` |
| 原始内容与设置 | `RAW_SOURCE`、`SETTINGS_DEFAULTS`、`FOOTER` |
| 首页 | `HOME_CONTENT` |

模板不写某个占位符时，生成器不会强制插入该部件。`STYLES` 和 `SCRIPTS` 可以完全省略，由调用者资源接管。只复制声明在 `styles` 与 `scripts` 的文件，并按当前页面的 `ROOT` 生成相对地址。

---

# Markdown 完整语法

## 章节指令

章节指令必须独占一行，代码块内的同名文本会被忽略：

```text
###chapter: 标题 | 摘要 | route-slug
```

标题和摘要可省略尾部字段；slug 只能包含字母、数字、点、下划线和短横线。旧的双段写法保持兼容。

## 围栏代码块

以三个反引号开头，在开头反引号后紧跟语言名；结束行同样使用三个反引号，单独占一行。示例中的代码会得到 Python 高亮和复制按钮：

```python
print("hello")
```

转换器先抽取围栏代码，交给 Pygments 高亮，再放回 Markdown 流中。代码块得到语言标签、复制按钮、隐藏纯文本副本；未识别的语言按 `text` 处理。

## 语义区块

推荐区块：

```markdown
###block_green_start
这是推荐写法。
###block_green_end
```

注意区块使用 `block_orange`，危险或易错区块使用 `block_red`。开始、结束名称必须成对。

功能卡片网格：

```markdown
###block_list_start
###block_item_start
### 功能一
说明文字。
###block_item_end
###block_item_start
### 功能二
说明文字。
###block_item_end
###block_list_end
```

`block_item` 单独使用会生成一张卡片。`block_ul` 会抽出其中的列表项，生成不带外层段落的简洁列表。区块可嵌套；内部内容递归执行同一转换流程。

## 标题与目录

HTML 标题由 BeautifulSoup 提取。已有 `id` 会保留，否则按小写文本生成；重复 ID 依次追加 `-2`、`-3`。`toc_depth` 之外的低层标题仍正常渲染，但不进入目录。

## 链接重写

单文件模式把相对 `.md` / `.markdown` 改为 `.html` 并保留查询串和锚点。站点模式先按“当前 Markdown 所在目录 + 链接路径”得到绝对源路径，再查当前 variant 和全局源文件映射。

若目标不是页面而是声明过的资源，链接改为从页面到输出资源的相对地址。外部 URL、`data:`、`mailto:` 和纯 `#` 锚点不参与改写。

## 变量替换

Markdown 和配置字符串里的 `{{VERSION}}`、`{{PRODUCT}}` 等由 `--var` 或 `build.variables` 替换。替换发生在 Markdown 解析之前，因此变量可以出现在标题、代码片段、链接和章节指令中。

## 完整源码按钮

在任意站点页面里单独写一行：

```markdown
###source_button: 文档源码
```

会生成一个半强调色按钮，跳转到当前语言 variant 的 `source.md`。冒号后的文字可自定义；不写时使用 `full_source.label`。它与侧栏左下角默认按钮共用同一个完整 Markdown 目标。

## 图片预览

正文中的标准 Markdown 图片会自动获得灯箱预览：点击图片或聚焦后按 Enter/空格打开；支持上一张/下一张、`+`/`-`/滚轮缩放、`0` 复位、放大后拖拽平移，以及 Esc、遮罩或关闭按钮退出。图片说明取自 Markdown 的 `alt` 文本。

不想启用预览的图片可附加 `data-no-preview` 属性（例如 `attr_list` 扩展后的 `![说明](image.png){ data-no-preview }`）。

## Python-Markdown 扩展

`tables` 始终启用。其他扩展在 `markdown.extensions` 中声明，例如 `footnotes`、`def_list`、`attr_list`。扩展参数写入 `markdown.configs`。自定义区块先处理，剩余 Markdown 再统一交给 Python-Markdown。

---

# ZufyDocs 参考手册

ZufyDocs 的公开接口由三部分组成：命令行入口、Python 函数和 `site.json` 配置模型。手册按使用任务拆分为独立页面，建议先完成快速开始，再按需要查阅对应章节。

## 从这里开始

第一次使用先看[快速开始](guide/quick-start.md)，它覆盖依赖安装、单文件转换、章节拆分和完整站点构建。需要确认参数优先级与脚本调用方式时查阅[命令行与 Python 入口](guide/cli.md)。

## 配置手册

[配置结构总览](config/overview.md)解释顶层字段、路径基准、变量和资源映射。[构建、设置与搜索](config/build.md)说明构建开关、浏览器设置和搜索分片；[页面、导航与首页](config/navigation.md)说明递归导航、章节路由和首页；[多语言、版本与模板](config/variants.md)说明 variant 和自定义模板。

## 语法手册

[Markdown 完整语法](syntax/markdown.md)逐项说明章节指令、围栏代码、语义区块、目录锚点、链接改写、变量和 Python-Markdown 扩展。每个语法都给出可复制的 Markdown 示例。

## 实现说明

[转换流水线](internals/pipeline.md)说明单个 Markdown 如何经过章节切分、代码占位、区块递归、BeautifulSoup 增强和模板套用。[站点构建流程](internals/site-build.md)说明 variant、两遍渲染、资源路径和搜索生成。[输出、校验与清理](internals/output.md)说明构建清单、旧文件删除边界、锚点检查和哈希运行时。

[视觉与 Fluent 动效](internals/design.md)记录设计变量、渐变态、缓动时长、键盘焦点和浏览器端动效开关。

---

# 转换流水线

## 总流程

单文件转换按六步执行：

1. 读取文本并替换配置变量。
2. 用 `###chapter:` 切分前言与章节。
3. 抽取并高亮围栏代码。
4. 递归处理语义区块。
5. 用 Python-Markdown 转换其余文本。
6. 用 BeautifulSoup 加标题 ID、目录、链接改写并套模板。

## 章节切分

`parse_chapters()` 按行扫描并维护围栏状态。代码围栏中的 `###chapter:` 不生效。每个章节保留标题、摘要、slug 和正文，前言留在索引页。

## 代码占位

围栏代码先替换成唯一占位符，避免 Python-Markdown 改写代码内容。Pygments 输出高亮 HTML，同时生成一份转义后的原始代码供复制。占位符完成后替换回最终结构。

## 语义区块递归

`process_custom_blocks()` 先找最外层区块。每个区块内部再次执行区块解析、代码抽取和 Markdown 转换。HTML 块处理完成后才嵌入父文档，因此卡片中的列表、代码和嵌套提示都能继续工作。

## 标题增强

Python-Markdown 输出先变为 BeautifulSoup 树。`enhance_content()` 为标题去除重复 ID，并按层级压栈生成目录树。目录节点包含级别、文字、slug 和子节点，供可折叠侧栏使用。

## 模板套用

普通模式将内容、阅读辅助、面包屑和上一页/下一页填入单页模板。章节模式对每个章节重复增强步骤，最后统一写搜索索引。站点模式改走多 variant 构建流程。

---

# 站点构建流程

## 配置解析

`build_site()` 先读取 JSON，合并 `build.variables` 与 `--var`，递归替换配置字符串，再解析 `build` 默认值。显式命令行参数覆盖主题、语言、目录、严格检查、清理和共享运行时。

## Variant 展开

`prepare_site_variants()` 为每个 variant 复制顶层配置并应用覆盖字段。随后 `load_site_model()` 把 `nav` / `pages` 递归展开，读取 Markdown，生成页面对象、分组树和源文件路由表。

## 两遍渲染

首遍渲染得到每个标题的搜索条目，并写出页面作为内容预览。全部 variant 完成后生成内容寻址的搜索元数据和分片；随后第二遍只更新指向最终搜索元数据的页面。所有页面共用按界面语言生成的运行时 CSS/JS。

## 资源与路由

每个页面的 `route` 决定输出目录深度，`site_root_prefix()` 计算返回输出根的 `../` 数量。导航、资源、原始 Markdown 和搜索链接都相对当前页面生成，因此同一份构建可放在域名根或任意子目录。

## 搜索生成

搜索条目按 `build.search.shard_size` 切片。每片写入带路径标识的 JavaScript，元文件记录版本、分片路径、前缀开关和字段权重。浏览器聚焦搜索框时显示更新状态，对 manifest 版本和 `localStorage` 缓存做差量加载；完成后立即重跑当前查询。评分函数分别检查标题、页面、分组、摘要和正文。

## 网页运行时

共享运行时包含侧栏折叠与拖拽调宽、主题切换、站点设置、目录滚动高亮、代码复制、搜索懒加载和返回顶部。设置保存在 `localStorage`；动效开关通过根节点 `data-site-motion` 关闭全部过渡与动画。

---

# 输出、校验与清理

## 输出文件

每个文档路由生成 `index.html` 和 `index.md`。站点根还包含 `.nojekyll`、`.zufydocs-manifest.json`、合并搜索 `search.json`、哈希运行时和搜索分片。配置声明的资源、样式、脚本与图标一并复制。

## 文件跟踪

生成器在构建开始时创建内存跟踪集合。正文写入、Markdown 副本、资源复制、图标与运行时写入都会登记绝对路径。构建结束时把仍在磁盘上的跟踪文件转成相对路径并排序，写入 `.zufydocs-manifest.json`。

## 旧文件清理

清理阶段读取上一次清单，计算 `旧集 - 本次集`。只删除这个差值中的文件，并向上尝试删除空目录。调用者在输出目录放置、且从未出现在清单里的文件不会被删除。

## 本地引用检查

校验器遍历本次生成的 HTML，读取 `a`、`img`、`script`、`link` 和 `source`。外部协议、`data:`、`//` 与纯锚点跳过；其余目标按页面目录解析。目录目标补 `index.html`，越出输出目录的路径直接报错。

如果 URL 带片段且目标是 HTML，校验器缓存目标文件所有 `id` 与 `a[name]`，确认片段存在。默认模式打印警告；`strict` 或 `--check` 使构建失败。

## 共享运行时

`build_runtime_assets()` 把基础 CSS 与站点 CSS 合并、把当前语言的运行时 JS 本地化，再分别用 SHA-256 前 10 位生成文件名。内容变化会得到新文件名，未变化时浏览器可长期复用缓存。

## 安全边界

清理只接受清单中的相对路径，并验证删除目标位于输出目录内。Variant 前缀、页面路由、模板路径和资源目标都会拒绝空段、`.`、`..` 或非法字符，避免把构建写到目标目录之外。

---

# 视觉与 Fluent 动效

## 设计目标

内置 `docs` 预设保留原有蓝色主色、字体层次和代码块语言，同时把交互状态统一成 Fluent 风格：亚克力表面、纯色状态层、细描边、柔和阴影、清晰焦点环，以及短而连续的缓动。

## 颜色与表面

浅色主题使用半透明白色表面，深色主题切换为深蓝灰表面。顶栏与侧栏使用 `backdrop-filter` 形成亚克力层，内容画布保持更实的底色以保证长文可读性。

主按钮、普通按钮、导航项和卡片共享一组纯色状态令牌，不使用装饰性渐变：

```css
--fluent-state-hover: #e6e6e6;
--fluent-state-pressed: #d6d6d6;
--fluent-state-selected: #b2d9ff;
--fluent-selected-fg: #000000;
--fluent-indicator: #0078d6;
```

这些值直接对应 ZufyUI 的 `Theme::Light()`：`ControlHover`、`ControlPressed`、`Selection`、`Text` 与 `Accent`。深色主题使用 `Theme::Dark()` 对应色。列表行高 28px、圆角 4px，选中文字保持主题文本色；指示器为 3px 宽、60% 行高的圆角条。搜索框高 30px、圆角 4px，默认 `SurfaceAlt` 与柔和描边，悬停平滑变为 `Surface` 和 `Accent`。它不绘制浏览器外焦点环；底部按 TextBox 的裁剪算法绘制 2.5px Accent 圆角描边，只保留整个矩形最下方 2.5px，因此底边和左右下圆角都会变成蓝色。

列表指示器沿用 `ListView` 的指数插值形式，并在网页端将速度调到 `18`：`1 - exp(-dt * 18)`。页面切换时通过会话存储保留旧位置，新页面用 `requestAnimationFrame` 追逐目标；搜索结果键盘选择复用同一函数。非强调 `Button` 使用 `Control → ControlHover → ControlPressed`、100ms EaseOutCubic 且无边框。`ComboBox` 按钮与选项悬停改为 80ms Fluent decelerate，弹层与箭头为 110ms decelerate，弹层从按钮左下贴边展开。

## 缓动

核心变量：

```css
--fluent-ease: cubic-bezier(.215, .61, .355, 1);
--fluent-fast: 80ms;
--fluent-normal: 140ms;
```

颜色、描边和阴影使用快速时长；布局宽度与面板状态使用常规时长。主题切换、侧栏展开、代码复制、搜索、语言菜单和设置面板都复用这组变量。

## 悬停与按压

按钮、导航、卡片和分页入口在悬停时不改变几何位置，不设置向上 `translateY`。状态变化来自纯色状态层、描边和轻微阴影。悬浮面板与内容画布只做 99.5% 到 100% 的淡入缩放。

点击区域保留 `:focus-visible` 的 2px 主色外环，键盘导航与鼠标悬停具有不同但协调的反馈。

## 动效开关

`settings.motion` 决定根节点初始 `data-site-motion`。用户关闭后，运行时根节点落入 `off` 状态，CSS 统一关闭整个站点的动画、过渡与平滑滚动；重新开启立即恢复，不需要重新构建。

系统 `prefers-reduced-motion` 与浏览器端动效开关相互独立，均能关闭非必要运动。

## 轨道与信息密度

页内目录固定为较窄的 188px 列，并通过 3px 指示条标记当前章节。标题右侧按钮可以整栏折叠为 38px 轨道，状态写入浏览器；每个有子标题的目录节点仍可单独折叠。版本从顶栏移到左下角侧栏页脚，顶栏只保留面包屑、语言、版本、搜索和设置等当前任务入口。
