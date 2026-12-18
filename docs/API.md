# md2html API 与配置参考

本文档描述 `mdapi2html.py` 的命令行入口、Python 调用入口，以及 `--site` 使用的 JSON 配置模型。

## 命令行入口

```text
python mdapi2html.py input.md output.html [options]
python mdapi2html.py --site site.json --outdir dist/ [options]
```

### 单文件与批量模式

| 参数 | 说明 |
| --- | --- |
| `input` | `.md` / `.markdown` 文件，或待批量转换的目录 |
| `output` | 单文件输出 HTML；站点模式下可作为输出目录 |
| `--all` | 转换目录下全部 Markdown 文件 |
| `--outdir DIR` | 批量模式或站点模式输出目录 |
| `--toc-depth N` | 大纲深度；普通模式默认 `3` |
| `--theme light\|dark\|auto` | 默认主题；普通模式默认 `light` |
| `--lang zh\|en` | 界面语言；普通模式默认 `zh` |
| `--var KEY=VALUE` | 替换 Markdown 和站点配置中的 `{{KEY}}`，可重复 |
| `--icon PATH` | 本地图标或 URL |

### 站点模式

| 参数 | 说明 |
| --- | --- |
| `--site SITE_JSON` | 按 JSON 配置构建多页静态站 |
| `--check` | 执行严格本地链接、资源、锚点检查 |
| `--strict` / `--no-strict` | 覆盖配置中的严格检查开关 |
| `--clean` / `--no-clean` | 覆盖旧生成文件清理开关 |
| `--shared-runtime` / `--no-shared-runtime` | 覆盖共享哈希 CSS/JS 开关 |

显式命令行值覆盖配置文件。`--check` 发现问题时进程以非零状态退出。

## Python 调用入口

`mdapi2html.py` 可直接作为模块导入：

```python
import mdapi2html

mdapi2html.convert_file(
    "guide.md",
    "guide.html",
    toc_depth=3,
    theme="light",
    lang="zh",
    variables={"VERSION": "1.0"},
    icon=None,
)

mdapi2html.build_site(
    "docs-site/site.json",
    out_dir="_site",
    check=True,
    variables={"VERSION": "1.0"},
)
```

`convert_all()` 接受输入目录、输出目录及与单文件模式相同的选项。函数失败时抛出异常；命令行入口会把异常写入标准错误并返回非零状态。

## 站点配置总览

`site.json` 的路径相对于配置文件所在目录解析。

```json
{
  "title": "My Docs",
  "description": "文档简介",
  "version": "v1.0",
  "layout": "docs",
  "theme": "light",
  "repo_url": "https://github.com/example/project",
  "repo_label": "项目仓库",
  "icon": "icon.ico",
  "build": {},
  "settings": {},
  "markdown": {},
  "components": {},
  "assets": [],
  "styles": [],
  "scripts": [],
  "templates": {},
  "home": {},
  "nav": [],
  "variants": []
}
```

### 构建配置 `build`

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `out_dir` | string | `site/` | 配置未通过命令行指定输出目录时使用 |
| `theme` | string | `light` | `light`、`dark` 或 `auto` |
| `lang` | string | `zh` | 默认界面语言 |
| `toc_depth` | number | `3` | 页内目录标题深度 |
| `strict` | boolean | `false` | 本地引用或锚点错误时构建失败 |
| `clean` | boolean | `true` | 根据构建清单删除过期生成文件 |
| `shared_runtime` | boolean | `true` | 生成带内容哈希的公共 CSS/JS |
| `variables` | object | `{}` | 配置和 Markdown 共用的占位符变量 |
| `search` | object | `{}` | 搜索分片、权重与前缀选项 |

`build.search`：

```json
{
  "shard_size": 120,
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
```

搜索分片只在首次搜索时加载；结果按字段权重、精确匹配和前缀匹配排序。

### 站点设置 `settings`

| 字段 | 默认值 | 说明 |
| --- | --- | --- |
| `reading_aid` | `false` | 是否默认显示原始 Markdown 阅读辅助 |
| `code_wrap` | `false` | 是否默认让长代码自动换行 |
| `motion` | `true` | 是否启用界面动画 |

这些值写入浏览器的初始状态。用户可在网页右上角设置面板中切换；选择保存在 `localStorage`。设置面板的开关由 `components.settings` 控制，阅读辅助节点本身由 `components.reading_aid` 控制。

### Markdown 配置 `markdown`

```json
{
  "extensions": ["footnotes", "def_list", "attr_list"],
  "configs": {
    "toc": { "permalink": false }
  }
}
```

`extensions` 传给 Python-Markdown；`tables` 始终启用。`configs` 原样传入 `Markdown(extension_configs=...)`。缺失的扩展模块会导致构建失败。

### 组件 `components`

`layout: "docs"` 预设支持以下布尔开关，未指定时保持默认值：

`sidebar`、`topbar`、`search`、`theme`、`settings`、`variant_switcher`、`toc`、`reading_aid`、`page_actions`、`page_navigation`、`footer`、`back_to_top`。

关闭 `search` 时不会生成搜索分片；关闭 `settings` 时不渲染设置面板；关闭 `reading_aid` 时不会生成隐藏的阅读辅助节点。

## 页面与导航

导航节点支持 `children` 递归嵌套：

```json
{
  "title": "开始",
  "items": [
    {
      "title": "指南",
      "children": [
        {
          "title": "安装",
          "source": "docs/install.md",
          "route": "guide/install/"
        }
      ]
    }
  ]
}
```

只包含 `children` 的节点会显示为分组标题，不生成页面。页面节点接受：

| 字段 | 说明 |
| --- | --- |
| `title` | 页面标题；缺省时读取 Markdown 的首个 H1 |
| `description` | 页面摘要与搜索描述 |
| `source` | Markdown 源文件，相对于配置目录 |
| `route` | 输出目录路由；最终生成 `route/index.html` |
| `split_chapters` | 为 `true` 时按 `###chapter:` 拆分 |
| `children` | 附加子节点 |
| `href` | 外部链接节点；与子节点一起使用时不会生成页面 |

没有分组导航时可省略 `nav`，直接提供 `"pages": [...]`。

### 章节拆分

```markdown
# 文档标题

###chapter: 快速开始 | 五分钟上手 | quick-start
## 安装

###chapter: 配置 | 完整字段说明 | configuration
## 字段
```

章节指令的三段依次为标题、摘要、可选路由 slug。省略 slug 时使用 `1/`、`2/`。总览输出到页面的基础路由。

## 首页

```json
{
  "eyebrow": "C++ / CLI",
  "title": "第一行\n第二行",
  "description": "首页简介",
  "primary_label": "开始使用",
  "primary_href": "guide/quick-start/",
  "secondary_label": "API",
  "secondary_href": "api/",
  "sample": {
    "title": "hello.py",
    "language": "python",
    "source": "hello.py",
    "note": "完整示例"
  },
  "paths_title": "按任务开始",
  "paths": [],
  "links": []
}
```

`primary_href`、`secondary_href` 和卡片链接可指向站点路由或外部 URL。`paths` 缺省时按导航分组自动生成卡片。任意 Markdown 首页使用：

```json
{ "home": { "source": "docs/home.md" } }
```

不提供 `home` 就不会生成根首页。

## 多语言与版本 `variants`

```json
{
  "variants": [
    {
      "id": "zh-v1",
      "locale": "zh",
      "locale_label": "简体中文",
      "version": "v1",
      "version_label": "v1",
      "prefix": "v1/zh/",
      "lang": "zh-CN",
      "ui_lang": "zh",
      "nav": []
    },
    {
      "id": "en-v1",
      "locale": "en",
      "locale_label": "English",
      "version": "v1",
      "version_label": "v1",
      "prefix": "v1/en/",
      "lang": "en",
      "ui_lang": "en",
      "nav": []
    }
  ]
}
```

Variant 可覆盖 `title`、`description`、`home`、`nav` / `pages`、`theme` 等顶层字段。`prefix` 同时作为该 variant 的首页路由。顶栏自动生成语言、版本选择器；搜索跨 variant 合并；上一篇/下一篇保持当前 variant 内导航。

## 模板与前端资源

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

自定义模板使用 `{{TOKEN}}` 占位符：

- 公共：`TITLE`、`DESCRIPTION`、`HTML_LANG`、`THEME`、`ROOT`、`ROUTE`、`BODY_CLASSES`、`ICON`、`STYLES`、`SCRIPTS`、`EXTRA_STYLES`、`EXTRA_SCRIPTS`
- 页面：`PAGE_TITLE`、`SIDEBAR`、`TOPBAR`、`BREADCRUMB`、`SETTINGS`、`CONTENT`、`PAGE_BODY`、`PREVNEXT`、`TOC`、`RAW_SOURCE`、`FOOTER`
- 首页：`HOME_CONTENT`

模板不包含某个占位符时，生成器不会强制插入相应部件。`STYLES` 和 `SCRIPTS` 也可省略，以完全使用调用者资源。默认 `docs` 预设使用共享运行时；`--no-shared-runtime` 可恢复逐页内嵌。

## Markdown 扩展语法

除标准 Markdown 外还支持：

- `###block_green_start` / `###block_green_end`：推荐与提示
- `###block_orange_start` / `###block_orange_end`：注意
- `###block_red_start` / `###block_red_end`：危险或易错
- `###block_list_start` / `###block_list_end`：功能卡片网格
- `###block_item_start` / `###block_item_end`：单张功能卡片
- `###block_ul_start` / `###block_ul_end`：简洁列表

这些区块可嵌套，内部的围栏代码同样高亮并提供复制按钮。

## 生成文件与检查

站点输出包括：

- 每个路由的 `index.html` 与原始 Markdown `index.md`
- `.md2html-manifest.json`：本次成功生成的相对路径集合
- `.nojekyll`
- `assets/md2html/runtime-<hash>.css|js`（共享运行时时）
- `search/meta-<hash>.js`、分片 `shard-*.js` 和合并版 `search.json`
- 配置声明的静态资源、自定义 CSS/JS 和模板输出

清理只针对旧构建清单中的文件，不会删除输出目录内调用者自己的文件。严格检查会验证生成 HTML 中的 `href`、`src`、本地目标存在性以及 HTML 锚点。

