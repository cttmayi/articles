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
- 顶部站点名称与“返回文章列表”链接
- `<header class="post-header">` 里的日期、唯一的一级标题和摘要
- `<article class="post">` 里的正文
- 底部站点页脚

一篇正文只有一个 `<h1>`。文章内部的章节从 `<h2>` 开始，小节使用 `<h3>`，不要为了字号跳过层级。

## 3. 样式只写进公共 CSS

文章 HTML 中禁止：

- 写 `<style>` 标签
- 给标签添加 `style="..."` 行内样式
- 为追求一次性的效果新增任意 CSS 类名

需要固定强调、图片说明、引用、代码块或表格时，使用现有语义标签和样式。确实需要全站新样式时，先改 `assets/style.css`，这样所有文章会一起受益。

## 4. 正文使用固定组件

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

### 代码

行内代码使用 `<code>`，独立代码块使用：

```html
<pre><code>示例代码</code></pre>
```

代码中的 `<` 和 `&` 要写成 `&lt;` 和 `&amp;`。

### 列表

无序列表使用 `<ul>`，有序列表使用 `<ol>`，每一项放在 `<li>` 中。

### 长文目录

长文章可以使用公共的可折叠目录，目录层级与正文的 `<h2>` 对应：

```html
<details class="article-toc" open>
  <summary>文章目录</summary>
  <ol>
    <li><a href="#section-one">第一节</a></li>
    <li><a href="#section-two">第二节</a></li>
  </ol>
</details>
```

对应章节标题要带相同的 `id`，例如 `<h2 id="section-one">第一节</h2>`。

### 摘要、文章信息和来源

长文可以在正文开头使用一次重点摘要：

```html
<aside class="summary-line">用一两句话概括全文最重要的结论。</aside>
```

翻译、转载或合写文章可以在文章头部添加作者和原文日期，由公共样式 `.post-meta` 负责排版。翻译说明使用 `<aside class="translation-note">`，文末来源和原文链接使用 `<p class="source-note">`。这些组件只能使用公共样式表中已经定义好的类名。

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

## 5. 日期和摘要

- 日期使用 `YYYY-MM-DD` 格式，与页面显示的“2026 年 12 月 24 日”保持一致。
- 摘要控制在一两句话，说明文章解决什么问题或讲什么内容。
- 在 `index.html` 中，文章列表按从新到旧排列。

## 6. 链接

- 站内链接使用相对路径，例如 `posts/why-html.html` 或 `../index.html`。
- 站外链接使用完整的 `https://` 地址。
- 链接文字要说明点击后会看到什么，避免只写“点击这里”。

## 7. 提交前自动检查

手动运行检查：

```bash
python3 scripts/check_posts.py
```

检查会确认：

- 文章文件名符合小写英文连字符规则
- 每篇文章都包含完整的页面结构和唯一的一级标题
- 标题、日期和摘要没有缺失
- 没有行内样式或 `<style>` 标签
- 所有站内链接和图片路径真实存在
- 本地文章图片位于 `assets/images/`
- 每篇文章都在首页出现，并且只出现一次

仓库配置了提交前检查和 GitHub Actions。只要检查不通过，提交或推送就会被阻止，因此不需要靠记忆维持格式。
