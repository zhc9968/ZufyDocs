# 快速开始

`mdapi2html.py` 有两种入口：直接转换 Markdown，或者读取 JSON 清单构建完整静态站。先选最小路径，再按需要启用章节、主题、搜索和模板。

## 安装依赖

```bash
pip install markdown pygments beautifulsoup4
```

转换器本身只有 `mdapi2html.py` 一个 Python 文件，生成结果不依赖 Python 运行环境。

## 转换一个文件

```bash
python mdapi2html.py input.md output.html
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
python mdapi2html.py manual.md manual.html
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
python mdapi2html.py --site site.json --outdir dist --check
```

每个路由生成 `route/index.html` 和原始 Markdown 副本。站点模式默认生成共享哈希 CSS/JS、分片搜索和构建清单。

