# 文章样式规范

这份规范的目的不是限制内容，而是让不同时间写的文章看起来像同一个站点里的作品。

## 1. 新建文章只用一条命令

```bash
python3 scripts/new_post.py "文章标题" english-url-slug --description "一句话摘要"
```

例如：

```bash
python3 scripts/new_post.py "我为什么写 HTML 文章" why-html --description "记录选择原生 HTML 写作的原因。"
```

命令会同时完成三件事：

- 根据 `templates/post.html` 创建 `posts/english-url-slug.html`
- 把文章卡片添加到 `index.html` 最上方
- 自动填入当天日期

文件名只使用小写英文字母、数字和连字符，例如 `why-html.html`。标题可以随时修改，网址保持简短稳定。

## 2. 页面结构不自行改动

每篇文章保留模板中的这些部分：

- `<head>` 里的字符集、视口、描述、标题和公共样式表
- 顶部站点标识和主导航（文章、关于、GitHub）
- 正文顶部的“返回文章列表”链接
- 位于 `.post-layout` 外部的 `<header class="post-header">`，包含日期、唯一的一级标题和摘要
- `<article class="post">` 里的正文
- 底部站点页脚

一篇正文只有一个 `<h1>`。文章内部的章节从 `<h2>` 开始，小节使用 `<h3>`，不要为了字号跳过层级。

## 3. 全站导航保持一致

所有页面使用同一套顶部导航：

```html
<nav class="site-nav" aria-label="主导航">
  <a href="../index.html" aria-current="true">文章</a>
  <a href="../about.html">关于</a>
  <a href="https://github.com/cttmayi/articles" target="_blank" rel="noopener noreferrer">GitHub<span aria-hidden="true"> ↗</span></a>
</nav>
```

首页位于站点根目录，链接使用 `index.html` 和 `about.html`；`posts/` 里的文章使用 `../index.html` 和 `../about.html`。首页的“文章”和关于页的“关于”使用 `aria-current="page"`，文章页的“文章”使用 `aria-current="true"` 表示当前栏目。

导航的顺序和链接会由检查脚本验证，不要在各页面自行增删项目。

## 4. 样式只写进公共 CSS

文章 HTML 中禁止：

- 写 `<style>` 标签
- 给标签添加 `style="..."` 行内样式
- 为追求一次性的效果新增任意 CSS 类名

需要固定强调、图片说明、引用、代码块或表格时，使用现有语义标签和样式。确实需要全站新样式时，先改 `assets/style.css`，这样所有文章会一起受益。

GitHub Pages 会缓存样式表。修改公共样式后，要同步更新所有页面和 `templates/post.html` 中样式表链接的 `?v=` 版本号，例如从 `style.css?v=20261224-04` 改成 `style.css?v=20261224-05`，避免访客继续看到旧样式。

## 5. 正文使用固定组件

### 视觉风格

全站采用原站文章引用的暖色编辑式设计：暖纸色背景、Georgia 与宋体风格的大号衬线标题、橙色强调色、细分隔线、带阴影的图片边框和留白充足的正文。新文章不要引入独立主题；如需调整视觉，只修改 `assets/style.css` 中的公共变量和规则。

### 段落和标题

```html
<p>正文段落。</p>

<h2>章节标题</h2>

<h3>小节标题</h3>
```

### 引用

```html
<blockquote>
  <p>被引用的内容。</p>
</blockquote>
```

### 图片

图片统一放进 `assets/images/`，在文章中这样引用：

```html
<figure>
  <img src="../assets/images/example.webp" alt="准确描述图片内容">
  <figcaption>图片说明或来源。</figcaption>
</figure>
```

优先使用 WebP 或压缩后的 JPG、PNG，并始终填写有意义的 `alt`。图片文件名同样使用小写英文、数字和连字符。

文章中的图片会自动支持点击放大：宽屏下可使用左右方向键切换，`Esc` 关闭，手机端可左右滑动切换。该功能由公共脚本 `assets/share.js` 自动启用，不需要在单篇文章中增加脚本、链接或额外类名；不要把需要执行跳转的图片包在 `<a>` 中。

### 代码

行内代码使用 `<code>`，独立代码块使用：

```html
<pre><code>示例代码</code></pre>
```

代码中的 `<` 和 `&` 要写成 `&lt;` 和 `&amp;`。

### 列表

无序列表使用 `<ul>`，有序列表使用 `<ol>`，每一项放在 `<li>` 中。

### 长文目录

长文章应在桌面端左侧显示固定的章节目录，窄屏时目录自动回到正文上方并保持可折叠。使用方式是在 `<body>` 加 `has-toc` 类，并把目录和正文放进同一个 `.post-layout`：

```html
<body class="has-toc">
  ...
  <main>
    <header class="post-header">
      ...
    </header>

    <div class="post-layout">
      <details class="article-toc" open>
        <summary>文章目录</summary>
        <ol>
          <li><a href="#section-one">第一节</a></li>
          <li><a href="#section-two">第二节</a></li>
        </ol>
      </details>

      <article class="post">
        ...正文...
      </article>
    </div>
  </main>
</body>
```

对应章节标题要带相同的 `id`，例如 `<h2 id="section-one">第一节</h2>`。目录通常列出所有主要 `<h2>`，也可以加入重要的 `<h3>`。检查脚本会验证目录中的每个锚点都真实存在，而且页面内不能出现重复的 `id`。

标题区放在 `.post-layout` 外部，才能横跨整页；目录与正文位于下方两栏。正文的第一个一级标题仍然是页面唯一的一级标题。

### 摘要、文章信息和来源

长文可以在正文开头使用一次重点摘要：

```html
<aside class="summary-line">用一两句话概括全文最重要的结论。</aside>
```

翻译、转载或合写文章可以在文章头部添加一行 `.post-eyebrow` 栏目说明，再用 `.post-meta` 排版作者、原文日期和本站日期。翻译说明使用 `<aside class="translation-note">`，文末来源和原文链接使用 `<p class="source-note">`。这些组件只能使用公共样式表中已经定义好的类名。

### 分享区

每篇文章末尾包含 `.post-share` 分享区：手机端使用系统分享菜单，所有设备都可以复制链接，宽屏下可展开本地生成的二维码。分享区和新文章模板已经包含相关按钮，不要自行删除。分享和图片放大交互统一由 `assets/share.js` 自动启用，二维码库为 `assets/vendor/qrcode.js`；脚本只操作当前页面 URL，不发送统计或跟踪请求。

### 视频

视频统一放进 `assets/videos/`，在文章中使用：

```html
<figure>
  <video controls preload="metadata" playsinline src="../assets/videos/example.mp4"></video>
  <figcaption>视频内容说明。</figcaption>
</figure>
```

视频下方必须提供文字说明，不能只依赖画面或声音传达信息。

### 原文对照

引用译文并保留原文时，在 `<blockquote>` 内使用 `<span class="original-text">` 标注原句。译文中保留的英文术语可以使用 `<code>`。

### 表格

表格外层使用 `<div class="table-wrap">`，窄屏时允许横向滚动：

```html
<div class="table-wrap">
  <table>
    <thead>
      <tr><th>项目</th><th>说明</th></tr>
    </thead>
    <tbody>
      <tr><td>示例</td><td>说明文字</td></tr>
    </tbody>
  </table>
</div>
```

## 6. 日期和摘要

- 日期使用 `YYYY-MM-DD` 格式，与页面显示的“2026 年 12 月 24 日”保持一致。
- 摘要控制在一两句话，说明文章解决什么问题或讲什么内容。
- 在 `index.html` 中，文章列表按从新到旧排列。

## 7. 链接

- 站内链接使用相对路径，例如 `posts/why-html.html` 或 `../index.html`。
- 站外链接使用完整的 `https://` 地址。
- 链接文字要说明点击后会看到什么，避免只写“点击这里”。

## 8. 提交前自动检查

手动运行检查：

```bash
python3 scripts/check_posts.py
```

检查会确认：

- 文章文件名符合小写英文连字符规则
- 每篇文章都包含完整的页面结构和唯一的一级标题
- 每个页面都包含一致的文章、关于和 GitHub 导航
- 每篇文章都包含分享区，并依次加载二维码库和公共文章脚本
- 长文目录使用左侧固定布局，所有章节锚点真实存在且不重复
- 标题、日期和摘要没有缺失
- 没有行内样式或 `<style>` 标签
- 所有站内链接和图片路径真实存在
- 本地文章图片位于 `assets/images/`
- 每篇文章都在首页出现，并且只出现一次

仓库配置了提交前检查和 GitHub Actions。只要检查不通过，提交或推送就会被阻止，因此不需要靠记忆维持格式。
