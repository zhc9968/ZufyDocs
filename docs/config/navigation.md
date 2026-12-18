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

