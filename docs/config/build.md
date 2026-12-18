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

