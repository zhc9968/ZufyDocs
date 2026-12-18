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

