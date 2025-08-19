<html lang="zh-CN"><head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>API 文档生成工具 - mdapi2html</title>
    <style>
        :root {
            --primary-color: #3498db;
            --secondary-color: #2980b9;
            --text-color: #333;
            --bg-color: #f9f9f9;
            --code-bg: #f0f0f0;
            --border-color: #ddd;
            --success-color: #2ecc71;
            --warning-color: #f39c12;
            --error-color: #e74c3c;
            --hover-shadow: 0 8px 16px rgba(0,0,0,0.1);
            --active-shadow: 0 4px 8px rgba(0,0,0,0.15);
        }
        
        @media (prefers-color-scheme: dark) {
            :root {
                --primary-color: #5dade2;
                --secondary-color: #3498db;
                --text-color: #ecf0f1;
                --bg-color: #2c3e50;
                --code-bg: #34495e;
                --border-color: #7f8c8d;
                --hover-shadow: 0 8px 16px rgba(0,0,0,0.3);
                --active-shadow: 0 4px 8px rgba(0,0,0,0.4);
            }
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: var(--text-color);
            background-color: var(--bg-color);
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .code-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background-color: rgba(0,0,0,0.1);
            padding: 5px 10px;
            border-radius: 5px 5px 0 0;
            font-size: 0.8em;
        }
        
        .code-language {
            color: var(--text-color);
            opacity: 0.8;
            font-weight: bold;
        }
        
        .copy-btn {
            background-color: var(--primary-color);
            color: white;
            border: none;
            padding: 3px 8px;
            border-radius: 3px;
            cursor: pointer;
            font-size: 0.7em;
            transition: all 0.3s ease;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .copy-btn:hover {
            transform: translateY(-2px);
            box-shadow: var(--hover-shadow);
        }
        
        .copy-btn:active {
            transform: translateY(0);
            box-shadow: var(--active-shadow);
        }

        /* 优化代码字体 */
        pre, code, .highlight {
            font-family: 'Fira Code', 'Consolas', 'Monaco', 'Andale Mono', monospace;
            font-size: 0.95em;
            line-height: 1.5;
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale;
        }
        
        pre {
            padding: 15px;
            overflow-x: auto;
            border-radius: 0 0 5px 5px;
            border-left: 4px solid var(--primary-color);
            tab-size: 4;
            background-color: var(--code-bg);
            margin: 0;
        }
        
        /* 优化代码高亮区域 */
        .highlight {
            background-color: var(--code-bg);
            border-radius: 0 0 5px 5px;
            padding: 0;
            margin: 0;
        }
        
        /* 优化代码容器 */
        .code-container {
            position: relative;
            margin: 20px 0;
            border-radius: 5px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            background-color: var(--code-bg);
            overflow: hidden;
            transition: transform 0.3s ease;
        }
        
        .code-container:hover {
            transform: translateY(-3px);
            box-shadow: var(--hover-shadow);
        }
        
        .back-to-top {
            position: fixed;
            bottom: 30px;
            right: 30px;
            background-color: var(--primary-color);
            color: white;
            width: 50px;
            height: 50px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            opacity: 0;
            visibility: hidden;
            transition: all 0.3s ease;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
            z-index: 100;
            animation: pulse 2s infinite;
        }
        
        .back-to-top.show {
            opacity: 1;
            visibility: visible;
        }
        
        .back-to-top:hover {
            transform: scale(1.1);
            animation: none;
        }
        
        h1, h2, h3 {
            color: var(--primary-color);
            margin-top: 1.5em;
            transition: all 0.3s ease;
        }
        
        h1:hover, h2:hover, h3:hover {
            transform: translateX(5px);
        }
        
        h1 {
            border-bottom: 2px solid var(--primary-color);
            padding-bottom: 10px;
        }
        
        code {
            font-family: 'Consolas', 'Courier New', monospace;
            background-color: var(--code-bg);
            padding: 2px 5px;
            border-radius: 3px;
            transition: all 0.2s;
        }
        
        code:hover {
            background-color: rgba(0,0,0,0.1);
        }
        
        .green {
            background-color: #e8f8f5;
            border-left: 4px solid var(--success-color);
            padding: 15px;
            margin: 20px 0;
            border-radius: 0 5px 5px 0;
            transition: all 0.3s ease;
        }
        
        .green:hover {
            transform: translateX(5px);
        }
        
        .orange {
            background-color: #fff8e6;
            border-left: 4px solid var(--warning-color);
            padding: 15px;
            margin: 20px 0;
            border-radius: 0 5px 5px 0;
            transition: all 0.3s ease;
        }
        
        .orange:hover {
            transform: translateX(5px);
        }
        
        .red {
            background-color: #ffebee;
            border-left: 4px solid var(--error-color);
            padding: 15px;
            margin: 20px 0;
            border-radius: 0 5px 5px 0;
            transition: all 0.3s ease;
        }
        
        .red:hover {
            transform: translateX(5px);
        }
        
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 15px 0;
        }
        
        th, td {
            border: 1px solid var(--border-color);
            padding: 8px 12px;
            text-align: left;
            transition: all 0.2s;
        }
        
        tr:hover td {
            background-color: rgba(0,0,0,0.05);
            transform: translateY(-1px);
        }
        
        th {
            background-color: var(--primary-color);
            color: white;
        }
        
        .feature-list {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }
        
        .feature-item {
            background-color: rgba(255,255,255,0.1);
            padding: 15px;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.05);
            transition: all 0.3s ease;
            transform: translateY(0);
            cursor: pointer;
            border: 1px solid rgba(0,0,0,0.05);
        }
        
        .feature-item:hover {
            transform: translateY(-5px) scale(1.02);
            box-shadow: var(--hover-shadow);
            background-color: rgba(255,255,255,0.15);
            z-index: 2;
        }
        
        .feature-item:active {
            transform: translateY(-2px) scale(1.01);
            box-shadow: var(--active-shadow);
        }
        
        ul {
            padding-left: 20px;
        }
        
        li {
            margin: 5px 0;
            transition: all 0.2s;
        }
        
        li:hover {
            transform: translateX(5px);
        }
        
        @media (max-width: 768px) {
            body {
                padding: 10px;
            }
            
            .feature-list {
                grid-template-columns: 1fr;
            }
            
            .back-to-top {
                width: 40px;
                height: 40px;
                bottom: 20px;
                right: 20px;
            }
        }
        
        pre { line-height: 125%; }
        td.linenos .normal { color: inherit; background-color: transparent; padding-left: 5px; padding-right: 5px; }
        span.linenos { color: inherit; background-color: transparent; padding-left: 5px; padding-right: 5px; }
        td.linenos .special { color: #000000; background-color: #ffffc0; padding-left: 5px; padding-right: 5px; }
        span.linenos.special { color: #000000; background-color: #ffffc0; padding-left: 5px; padding-right: 5px; }
        .highlight .hll { background-color: #ffffcc }
        .highlight { background: #f8f8f8; }
        .highlight .c { color: #3D7B7B; font-style: italic }
        .highlight .err { border: 1px solid #F00 }
        .highlight .k { color: #008000; font-weight: bold }
        .highlight .o { color: #666 }
        .highlight .ch { color: #3D7B7B; font-style: italic }
        .highlight .cm { color: #3D7B7B; font-style: italic }
        .highlight .cp { color: #9C6500 }
        .highlight .cpf { color: #3D7B7B; font-style: italic }
        .highlight .c1 { color: #3D7B7B; font-style: italic }
        .highlight .cs { color: #3D7B7B; font-style: italic }
        .highlight .gd { color: #A00000 }
        .highlight .ge { font-style: italic }
        .highlight .ges { font-weight: bold; font-style: italic }
        .highlight .gr { color: #E40000 }
        .highlight .gh { color: #000080; font-weight: bold }
        .highlight .gi { color: #008400 }
        .highlight .go { color: #717171 }
        .highlight .gp { color: #000080; font-weight: bold }
        .highlight .gs { font-weight: bold }
        .highlight .gu { color: #800080; font-weight: bold }
        .highlight .gt { color: #04D }
        .highlight .kc { color: #008000; font-weight: bold }
        .highlight .kd { color: #008000; font-weight: bold }
        .highlight .kn { color: #008000; font-weight: bold }
        .highlight .kp { color: #008000 }
        .highlight .kr { color: #008000; font-weight: bold }
        .highlight .kt { color: #B00040 }
        .highlight .m { color: #666 }
        .highlight .s { color: #BA2121 }
        .highlight .na { color: #687822 }
        .highlight .nb { color: #008000 }
        .highlight .nc { color: #00F; font-weight: bold }
        .highlight .no { color: #800 }
        .highlight .nd { color: #A2F }
        .highlight .ni { color: #717171; font-weight: bold }
        .highlight .ne { color: #CB3F38; font-weight: bold }
        .highlight .nf { color: #00F }
        .highlight .nl { color: #767600 }
        .highlight .nn { color: #00F; font-weight: bold }
        .highlight .nt { color: #008000; font-weight: bold }
        .highlight .nv { color: #19177C }
        .highlight .ow { color: #A2F; font-weight: bold }
        .highlight .w { color: #BBB }
        .highlight .mb { color: #666 }
        .highlight .mf { color: #666 }
        .highlight .mh { color: #666 }
        .highlight .mi { color: #666 }
        .highlight .mo { color: #666 }
        .highlight .sa { color: #BA2121 }
        .highlight .sb { color: #BA2121 }
        .highlight .sc { color: #BA2121 }
        .highlight .dl { color: #BA2121 }
        .highlight .sd { color: #BA2121; font-style: italic }
        .highlight .s2 { color: #BA2121 }
        .highlight .se { color: #AA5D1F; font-weight: bold }
        .highlight .sh { color: #BA2121 }
        .highlight .si { color: #A45A77; font-weight: bold }
        .highlight .sx { color: #008000 }
        .highlight .sr { color: #A45A77 }
        .highlight .s1 { color: #BA2121 }
        .highlight .ss { color: #19177C }
        .highlight .bp { color: #008000 }
        .highlight .fm { color: #00F }
        .highlight .vc { color: #19177C }
        .highlight .vg { color: #19177C }
        .highlight .vi { color: #19177C }
        .highlight .vm { color: #19177C }
        .highlight .il { color: #666 }
        
        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.05); }
            100% { transform: scale(1); }
        }
    </style>
</head>
<body>
    <h1>API 文档生成工具 - mdapi2html</h1>
<h2>概述</h2>
<p>mdapi2html 是一个将自定义 Markdown 格式转换为美观 HTML 文档的工具，特别适合生成 API 文档。</p>
<div class="code-container">
    <div class="code-header">
        <span class="code-language">python</span>
        <button class="copy-btn" onmouseenter="animateButton(this)" onclick="copyCode('code-d519fa97', this)">复制</button>
    </div>
    <div class="highlight"><pre><span></span><span class="c1"># 核心功能代码示例</span>
<span class="k">def</span><span class="w"> </span><span class="nf">convert_markdown_to_html</span><span class="p">(</span><span class="n">input_file</span><span class="p">,</span> <span class="n">output_file</span><span class="p">):</span>
    <span class="c1"># 读取Markdown文件</span>
    <span class="c1"># 处理自定义区块</span>
    <span class="c1"># 生成HTML文档</span>
</pre></div>

    <pre id="code-d519fa97" style="display: none;"># 核心功能代码示例
def convert_markdown_to_html(input_file, output_file):
    # 读取Markdown文件
    # 处理自定义区块
    # 生成HTML文档</pre>
</div>

<h2>功能特性</h2>
<div class="feature-list">
<div class="feature-item" onmouseover="animateFeature(this)" onmouseout="resetFeature(this)">
<p><strong>代码高亮</strong><br>
支持多种编程语言的语法高亮显示</p>
</div>
<div class="feature-item" onmouseover="animateFeature(this)" onmouseout="resetFeature(this)">
<p><strong>自定义区块</strong><br>
提供多种预定义区块类型（绿色/橙色/红色）</p>
</div>
<div class="feature-item" onmouseover="animateFeature(this)" onmouseout="resetFeature(this)">
<p><strong>响应式设计</strong><br>
自动适配桌面和移动设备</p>
</div>
<div class="feature-item" onmouseover="animateFeature(this)" onmouseout="resetFeature(this)">
<p><strong>复制功能</strong><br>
一键复制代码块内容</p>
</div>
</div>

<h2>自定义区块语法</h2>
<h3>基础区块</h3>
<div class="code-container">
    <div class="code-header">
        <span class="code-language">markdown</span>
        <button class="copy-btn" onmouseenter="animateButton(this)" onclick="copyCode('code-1e08407c', this)">复制</button>
    </div>
    <div class="highlight"><pre><span></span><span class="gu">###block_green_start</span>
这是绿色信息区块（提示信息）
<span class="gu">###block_green_end</span>

<span class="gu">###block_orange_start</span>
这是橙色警告区块（注意事项）
<span class="gu">###block_orange_end</span>

<span class="gu">###block_red_start</span>
这是红色错误区块（重要警告）
<span class="gu">###block_red_end</span>
</pre></div>

    <pre id="code-1e08407c" style="display: none;"><div class="green">
<p>这是绿色信息区块（提示信息）</p>
</div>

<div class="orange">
<p>这是橙色警告区块（注意事项）</p>
</div>

<div class="red">
<p>这是红色错误区块（重要警告）</p>
</div></pre>
</div>

<h3>列表区块</h3>
<div class="code-container">
    <div class="code-header">
        <span class="code-language">markdown</span>
        <button class="copy-btn" onmouseenter="animateButton(this)" onclick="copyCode('code-24e20640', this)">复制</button>
    </div>
    <div class="highlight"><pre><span></span><span class="gu">###block_list_start</span>
<span class="gu">###block_item_start</span>
列表项 1
<span class="gu">###block_item_end</span>
<span class="gu">###block_item_start</span>
列表项 2
<span class="gu">###block_item_end</span>
<span class="gu">###block_list_end</span>
</pre></div>

    <pre id="code-24e20640" style="display: none;"><div class="feature-list">
<div class="feature-item" onmouseover="animateFeature(this)" onmouseout="resetFeature(this)">
<p>列表项 1</p>
</div>
<div class="feature-item" onmouseover="animateFeature(this)" onmouseout="resetFeature(this)">
<p>列表项 2</p>
</div>
</div></pre>
</div>

<h3>无序列表</h3>
<div class="code-container">
    <div class="code-header">
        <span class="code-language">markdown</span>
        <button class="copy-btn" onmouseenter="animateButton(this)" onclick="copyCode('code-7e88d70e', this)">复制</button>
    </div>
    <div class="highlight"><pre><span></span><span class="gu">###block_ul_start</span>
<span class="k">-</span><span class="w"> </span>项目 1
<span class="k">-</span><span class="w"> </span>项目 2
<span class="k">-</span><span class="w"> </span>项目 3
<span class="gu">###block_ul_end</span>
</pre></div>

    <pre id="code-7e88d70e" style="display: none;"><ul>
<li>项目 1</li><li>项目 2</li><li>项目 3</li>
</ul></pre>
</div>

<h2>使用示例</h2>
<div class="orange">
<p><strong>重要提示</strong><br>
确保输入文件使用 UTF-8 编码</p>
</div>

<div class="code-container">
    <div class="code-header">
        <span class="code-language">bash</span>
        <button class="copy-btn" onmouseenter="animateButton(this)" onclick="copyCode('code-3366ad97', this)">复制</button>
    </div>
    <div class="highlight"><pre><span></span><span class="c1"># 运行命令示例</span>
python<span class="w"> </span>mdapi2html.py
输入文件:<span class="w"> </span>example.md
输出文件:<span class="w"> </span>api_documentation.html
</pre></div>

    <pre id="code-3366ad97" style="display: none;"># 运行命令示例
python mdapi2html.py
输入文件: example.md
输出文件: api_documentation.html</pre>
</div>

<div class="green">
<p><strong>成功提示</strong><br>
转换完成后会显示成功消息</p>
</div>

<h2>输出效果</h2>
<table>
<thead>
<tr>
<th>元素类型</th>
<th>样式特征</th>
</tr>
</thead>
<tbody>
<tr>
<td>代码块</td>
<td>悬浮效果 + 复制按钮</td>
</tr>
<tr>
<td>标题</td>
<td>悬停平移效果</td>
</tr>
<tr>
<td>表格行</td>
<td>悬停高亮</td>
</tr>
<tr>
<td>特性项</td>
<td>卡片式设计 + 悬停动画</td>
</tr>
<tr>
<td>返回顶部按钮</td>
<td>右下角固定 + 呼吸动画</td>
</tr>
</tbody>
</table>
<h2>注意事项</h2>
<div class="red">
<p><strong>错误处理</strong><br>
如果输入文件不存在，程序会报错退出</p>
</div>

<ul>
<li>支持亮色/暗色模式自动切换</li><li>所有动画效果均可通过CSS调整</li><li>代码块语言自动检测（默认text）</li>
</ul>

<h2>总结</h2>
<p>mdapi2html 简化了 API 文档创建流程，通过自定义区块语法和精美样式，帮助开发者快速生成专业文档。</p>
<div class="code-container">
    <div class="code-header">
        <span class="code-language">python</span>
        <button class="copy-btn" onmouseenter="animateButton(this)" onclick="copyCode('code-30d323b6', this)">复制</button>
    </div>
    <div class="highlight"><pre><span></span><span class="k">if</span> <span class="vm">__name__</span> <span class="o">==</span> <span class="s2">"__main__"</span><span class="p">:</span>
    <span class="c1"># 程序入口</span>
    <span class="c1"># 获取用户输入</span>
    <span class="c1"># 执行转换</span>
</pre></div>

    <pre id="code-30d323b6" style="display: none;">if __name__ == "__main__":
    # 程序入口
    # 获取用户输入
    # 执行转换</pre>
</div>
    
    <div class="back-to-top show" id="backToTop" onmouseover="animateBackToTop(this)" onmouseout="resetBackToTop(this)">↑</div>
    
    <script>
        const backToTopBtn = document.getElementById('backToTop');
        
        window.addEventListener('scroll', () => {
            if (window.pageYOffset > 300) {
                backToTopBtn.classList.add('show');
            } else {
                backToTopBtn.classList.remove('show');
            }
        });
        
        backToTopBtn.addEventListener('click', () => {
            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        });
        
        function copyCode(id, btn) {
            const codeElement = document.getElementById(id);
            const textArea = document.createElement('textarea');
            textArea.value = codeElement.textContent;
            document.body.appendChild(textArea);
            textArea.select();
            
            try {
                const successful = document.execCommand('copy');
                if(successful) {
                    // 添加动画效果
                    btn.textContent = '已复制!';
                    btn.style.backgroundColor = '#2ecc71';
                    setTimeout(() => {
                        btn.textContent = '复制';
                        btn.style.backgroundColor = '';
                        // 修复：重置位置和阴影
                        btn.style.transform = '';
                        btn.style.boxShadow = '';
                    }, 2000);
                }
            } catch(err) {
                console.error('复制失败:', err);
            }
            
            document.body.removeChild(textArea);
        }
        
        // 动画效果函数
        function animateButton(btn) {
            btn.style.transform = 'translateY(-3px)';
            btn.style.boxShadow = '0 4px 8px rgba(0,0,0,0.2)';
        }
        
        function animateFeature(item) {
            item.style.transform = 'translateY(-5px) scale(1.02)';
            item.style.boxShadow = '0 8px 16px rgba(0,0,0,0.1)';
            item.style.zIndex = '2';
        }
        
        function resetFeature(item) {
            item.style.transform = '';
            item.style.boxShadow = '';
            item.style.zIndex = '';
        }
        
        function animateBackToTop(btn) {
            btn.style.transform = 'scale(1.1)';
            btn.style.backgroundColor = '#2ecc71';
        }
        
        function resetBackToTop(btn) {
            btn.style.transform = '';
            btn.style.backgroundColor = '';
        }
    </script>


</body></html>