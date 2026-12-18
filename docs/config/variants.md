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

