# ZufyDocs 参考手册

ZufyDocs 的公开接口由三部分组成：命令行入口、Python 函数和 `site.json` 配置模型。手册按使用任务拆分为独立页面，建议先完成快速开始，再按需要查阅对应章节。

## 从这里开始

第一次使用先看[快速开始](guide/quick-start.md)，它覆盖依赖安装、单文件转换、章节拆分和完整站点构建。需要确认参数优先级与脚本调用方式时查阅[命令行与 Python 入口](guide/cli.md)。

## 配置手册

[配置结构总览](config/overview.md)解释顶层字段、路径基准、变量和资源映射。[构建、设置与搜索](config/build.md)说明构建开关、浏览器设置和搜索分片；[页面、导航与首页](config/navigation.md)说明递归导航、章节路由和首页；[多语言、版本与模板](config/variants.md)说明 variant 和自定义模板。

## 语法手册

[Markdown 完整语法](syntax/markdown.md)逐项说明章节指令、围栏代码、语义区块、目录锚点、链接改写、变量和 Python-Markdown 扩展。每个语法都给出可复制的 Markdown 示例。

## 实现说明

[转换流水线](internals/pipeline.md)说明单个 Markdown 如何经过章节切分、代码占位、区块递归、BeautifulSoup 增强和模板套用。[站点构建流程](internals/site-build.md)说明 variant、两遍渲染、资源路径和搜索生成。[输出、校验与清理](internals/output.md)说明构建清单、旧文件删除边界、锚点检查和哈希运行时。

[视觉与 Fluent 动效](internals/design.md)记录设计变量、渐变态、缓动时长、键盘焦点和浏览器端动效开关。

