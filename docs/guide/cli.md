# 命令行与 Python 入口

## 命令行形式

```text
python mdapi2html.py input.md output.html [options]
python mdapi2html.py --site site.json --outdir dist/ [options]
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
import mdapi2html

mdapi2html.convert_file(
    "guide.md",
    "guide.html",
    toc_depth=3,
    theme="light",
    lang="zh",
    variables={"VERSION": "1.0"},
)

mdapi2html.build_site(
    "docs-site/site.json",
    out_dir="_site",
    check=True,
)
```

批量入口是 `convert_all(input_dir, out_dir, ...)`。这三个函数与命令行共享转换和构建逻辑。

