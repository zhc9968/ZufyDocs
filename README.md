# mdapi2html

> 一个单文件的 Markdown → HTML 转换器，专为 API 文档和项目说明设计。

把 `.md` 变成一套漂亮、可交互、能互相跳转的 HTML 文档：自动生成侧边大纲、支持深浅主题切换、代码高亮一键复制，**可以按章节拆分成多页**，并且文档之间的链接会自动从 `.md` 改写为 `.html`。

- 仓库地址：<https://gitee.com/zhc9968/md2html>
- 许可证：GPL-2.0

## 特性一览

###block_green_start
**自动大纲（本页总览）**：自动提取 `h1`–`h3` 标题生成侧边目录，**按标题层级缩进**，随页面滚动**高亮当前章节并自动滚动到可见位置**，点击平滑跳转；每一级都**可单独折叠**，折叠状态会被记住。窄屏时自动折叠，给正文让位。
###block_green_end

###block_green_start
**章节化（多页文档）**：用一个指令 `###chapter:` 就能把一篇长文拆成多个章节页，自动生成索引页、章节预览卡片、侧边章节列表，以及**上一章 / 下一章跳转框**。
###block_green_end

###block_green_start
**主题切换**：右上角一键在**浅色 / 深色**之间切换，选择会写入 `localStorage`，下次打开保持；未选择时跟随系统 `prefers-color-scheme`。
###block_green_end

###block_green_start
**兼容文件跳转**：文档里写 `[看这里](api.md#某个小节)`，转换后会自动变成 `api.html#某个小节`。配合 `--all` 可以把整个目录一次性转成可互相跳转的 HTML 站点。
###block_green_end

###block_orange_start
**代码高亮 + 复制**：基于 Pygments；每个代码块右上角有「复制」按钮，悬停时**放大高亮**（不再上下跳动），点击后提示「已复制」。
###block_orange_end

###block_green_start
**阅读辅助（面向 AI）**：每个页面 / 章节顶部都有一个可折叠的「阅读辅助」框，展开即可查看**本页原始 Markdown 源码**；同时页面顶部内嵌一段**对 AI 智能体的隐藏提示**，引导 AI 直接读取该原始内容——它与渲染后的正文一致，但去掉了 HTML 结构与动画特效，能用更低的噪声快速理解内容。
###block_green_end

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

执行：

```bash
python mdapi2html.py guide.md guide.html
```

会生成：

```text
guide.html       # 索引页：前言 + 章节预览卡片
guide.1.html     # 第 1 章
guide.2.html     # 第 2 章
...
```

每个章节页都带：

- **面包屑**：`文档名 / 第 N 章 · 章节名`
- **页头**：章节序号、名称、简介
- **左侧章节列表**：可在章节间直接跳转，当前位置高亮
- **本页总览**：该章节内部的标题大纲（缩进 + 可折叠）
- **底部跳转框**：左「上一章」、右「下一章」，显示章节名称与简介；首章指向目录，末章指向目录
- 索引页则是所有章节的**预览卡片**，点击进入对应章节

> `###chapter:` 指令的标题用于页面标题、章节列表和跳转框；章节正文建议从 `##` 开始（页头已经展示章节名，不必再写 `#`）。

## 命令行参数

| 参数 | 说明 |
| --- | --- |
| `input` | 输入 Markdown 文件，或目录（目录等价于 `--all`） |
| `output` | 输出 HTML 文件 |
| `--toc-depth N` | 大纲提取层级，默认 `3`（即 h1–h3） |
| `--theme light\|dark\|auto` | 默认主题，默认 `light` |
| `--lang zh\|en` | 界面文案语言（目录、章节、本页总览、阅读辅助、上一章/下一章、复制等），默认 `zh` |
| `--all` | 批量转换目录下所有 `.md` / `.markdown` |
| `--outdir DIR` | 批量模式下的输出目录（保持相对目录结构） |

## 批量转换：生成可互相跳转的文档站点

```text
docs/
├── README.md        # 里面写着 [API 文档](api.md)
└── api.md
```

```bash
python mdapi2html.py --all docs/ --outdir site/
```

```text
site/
├── README.html      # 链接已自动变成 <a href="api.html">
└── api.html
```

所有指向 `api.md` 的链接都会被改写成 `api.html`，带锚点的 `api.md#标题` 也会保留锚点。

## 自定义区块

除了标准 Markdown，工具还支持几种语义化区块：

```markdown
###block_green_start
绿色提示：一段成功的说明。
###block_green_end

###block_orange_start
橙色警告：需要注意的地方。
###block_orange_end

###block_red_start
红色危险：禁止 / 错误示范。
###block_red_end
```

- `green` / `orange` / `red`：带左侧色条的提示区块；
- `list` + `item`：自动排成响应式网格的**特性卡片**；
- `ul`：渲染成简洁的无序列表。

###block_list_start
###block_item_start
**代码高亮**
基于 Pygments，支持 500+ 语言。
###block_item_end
###block_item_start
**一键复制**
悬停放大高亮，点击后反馈「已复制」。
###block_item_end
###block_item_start
**响应式**
窄屏自动重排大纲、卡片与跳转框。
###block_item_end
###block_list_end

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
├── README.md         # 本文件
├── README.html       # 由本工具自身生成的文档
└── LICENSE           # GPL-2.0
```

## 许可证

本项目采用 **GPL-2.0** 许可证，详见 [LICENSE](LICENSE)。
