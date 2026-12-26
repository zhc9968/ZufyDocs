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

