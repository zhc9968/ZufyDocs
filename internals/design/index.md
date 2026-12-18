# 视觉与 Fluent 动效

## 设计目标

内置 `docs` 预设保留原有蓝色主色、字体层次和代码块语言，同时把交互状态统一成 Fluent 风格：亚克力表面、纯色状态层、细描边、柔和阴影、清晰焦点环，以及短而连续的缓动。

## 颜色与表面

浅色主题使用半透明白色表面，深色主题切换为深蓝灰表面。顶栏与侧栏使用 `backdrop-filter` 形成亚克力层，内容画布保持更实的底色以保证长文可读性。

主按钮、普通按钮、导航项和卡片共享一组纯色状态令牌，不使用装饰性渐变：

```css
--fluent-state-hover: #e6e6e6;
--fluent-state-pressed: #d6d6d6;
--fluent-state-selected: #b2d9ff;
--fluent-selected-fg: #000000;
--fluent-indicator: #0078d6;
```

这些值直接对应 ZufyUI 的 `Theme::Light()`：`ControlHover`、`ControlPressed`、`Selection`、`Text` 与 `Accent`。深色主题使用 `Theme::Dark()` 对应色。列表行高 28px、圆角 4px，选中文字保持主题文本色；指示器为 3px 宽、60% 行高的圆角条。搜索框高 30px、圆角 4px，默认 `SurfaceAlt` 与柔和描边，悬停平滑变为 `Surface` 和 `Accent`。它不绘制浏览器外焦点环；底部按 TextBox 的裁剪算法绘制 2.5px Accent 圆角描边，只保留整个矩形最下方 2.5px，因此底边和左右下圆角都会变成蓝色。

列表指示器沿用 `ListView` 的指数插值形式，并在网页端将速度调到 `18`：`1 - exp(-dt * 18)`。页面切换时通过会话存储保留旧位置，新页面用 `requestAnimationFrame` 追逐目标；搜索结果键盘选择复用同一函数。非强调 `Button` 使用 `Control → ControlHover → ControlPressed`、100ms EaseOutCubic 且无边框。`ComboBox` 按钮与选项悬停改为 80ms Fluent decelerate，弹层与箭头为 110ms decelerate，弹层从按钮左下贴边展开。

## 缓动

核心变量：

```css
--fluent-ease: cubic-bezier(.215, .61, .355, 1);
--fluent-fast: 80ms;
--fluent-normal: 140ms;
```

颜色、描边和阴影使用快速时长；布局宽度与面板状态使用常规时长。主题切换、侧栏展开、代码复制、搜索、语言菜单和设置面板都复用这组变量。

## 悬停与按压

按钮、导航、卡片和分页入口在悬停时不改变几何位置，不设置向上 `translateY`。状态变化来自纯色状态层、描边和轻微阴影。悬浮面板与内容画布只做 99.5% 到 100% 的淡入缩放。

点击区域保留 `:focus-visible` 的 2px 主色外环，键盘导航与鼠标悬停具有不同但协调的反馈。

## 动效开关

`settings.motion` 决定根节点初始 `data-site-motion`。用户关闭后，运行时根节点落入 `off` 状态，CSS 统一关闭整个站点的动画、过渡与平滑滚动；重新开启立即恢复，不需要重新构建。

系统 `prefers-reduced-motion` 与浏览器端动效开关相互独立，均能关闭非必要运动。

## 轨道与信息密度

页内目录固定为较窄的 188px 列，并通过 3px 指示条标记当前章节。标题右侧按钮可以整栏折叠为 38px 轨道，状态写入浏览器；每个有子标题的目录节点仍可单独折叠。版本从顶栏移到左下角侧栏页脚，顶栏只保留面包屑、语言、版本、搜索和设置等当前任务入口。

