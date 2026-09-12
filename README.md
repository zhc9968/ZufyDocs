# mdapi2html

> 一个单文件的 Markdown → HTML 转换器，专为 API 文档和项目说明设计。

把 `.md` 变成一套漂亮、可交互、能互相跳转的 HTML 文档：自动生成侧边大纲、支持深浅主题切换、代码高亮一键复制，并且**文档之间的链接会自动从 `.md` 改写为 `.html`**。

- 仓库地址：<https://gitee.com/zhc9968/md2html>
- 许可证：GPL-2.0

## 特性一览

###block_green_start
**自动大纲（本页总览）**：自动提取 `h1`–`h3` 标题生成侧边栏目录，随页面滚动**高亮当前章节**，点击平滑跳转。侧边栏可**折叠**，折叠状态会被记住。
###block_green_end

###block_green_start
**主题切换**：右上角一键在**浅色 / 深色**之间切换，选择会写入 `localStorage`，下次打开保持；未选择时跟随系统 `prefers-color-scheme`。
###block_green_end

###block_green_start
**兼容文件跳转**：文档里写 `[看这里](api.md#某个小节)`，转换后会自动变成 `api.html#某个小节`。配合 `--all` 可以把整个目录一次性转成可互相跳转的 HTML 站点。
###block_green_end

###block_orange_start
**代码高亮 + 复制**：基于 Pygments，支持语言自动识别；每个代码块右上角有「复制」按钮。
###block_orange_end

## 安装依赖

```bash
pip install markdown pygments beautifulsoup4
```

## 快速开始

转换单个文件：

```bash
python mdapi2html.py input.md output.html
```

输出的 `output.html` 已经包含内联的 CSS / JS，**无需任何外部资源**，直接双击或丢到静态服务器即可。

## 命令行参数

| 参数 | 说明 |
| --- | --- |
| `input` | 输入 Markdown 文件，或目录（目录等价于 `--all`） |
| `output` | 输出 HTML 文件 |
| `--toc-depth N` | 大纲提取层级，默认 `3`（即 h1–h3） |
| `--theme light\|dark\|auto` | 默认主题，默认 `light` |
| `--all` | 批量转换目录下所有 `.md` / `.markdown` |
| `--outdir DIR` | 批量模式下的输出目录（保持相对目录结构） |

## 批量转换：生成可互相跳转的文档站点

假设目录结构如下：

```text
docs/
├── README.md        # 里面写着 [API 文档](api.md)
└── api.md
```

执行：

```bash
python mdapi2html.py --all docs/ --outdir site/
```

结果：

```text
site/
├── README.html      # 链接已自动变成 <a href="api.html">
└── api.html
```

`README.html` 里所有指向 `api.md` 的链接都会被改写成 `api.html`，带锚点的 `api.md#标题` 也会保留锚点。于是两个页面之间可以正常互相跳转。

## 自定义区块

除了标准 Markdown，工具还支持几种语义化区块，用来写提示、警告、特性卡片：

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

###block_list_start
###block_item_start
###block_item_end
###block_list_end
```

其中：

- `green` / `orange` / `red`：带左侧色条的提示区块；
- `list` + `item`：自动排成响应式网格的**特性卡片**；
- `ul`：把内容渲染成简洁的无序列表。

###block_list_start
###block_item_start
**代码高亮**
基于 Pygments，支持 500+ 语言。
###block_item_end
###block_item_start
**一键复制**
右上角按钮，点击后反馈「已复制」。
###block_item_end
###block_item_start
**响应式**
窄屏自动隐藏/重排大纲与卡片。
###block_item_end
###block_list_end

## 工作原理

1. 先扫描并高亮 ```` ``` ```` 围栏代码块，替换为占位符；
2. 处理自定义区块（可嵌套），内部内容递归转换；
3. 用 Python-Markdown 转换剩余 Markdown；
4. 用 BeautifulSoup 给标题加锚点、生成大纲树、改写 `.md` 链接；
5. 套用内置 HTML 模板（内联 CSS/JS）输出。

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
