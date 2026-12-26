# 固定组件

正文只使用公共样式中已经定义的组件。不要给组件增加行内样式或临时类名。

## 段落与标题

```html
<p>正文段落。</p>

<h2 id="section-one">第一节</h2>
<p>第一节正文。</p>

<h3 id="subsection-one">小节</h3>
<p>小节正文。</p>
```

## 重点摘要

```html
<aside class="summary-line">用一两句话概括全文最重要的结论。</aside>
```

## 引用

```html
<blockquote>
  <p>被引用的内容。</p>
</blockquote>
```

保留原文对照：

```html
<blockquote>
  <p>“译文或引文内容。”</p>
  <span class="original-text">“Original quotation.”</span>
</blockquote>
```

## 图片

```html
<figure>
  <img src="assets/images/example.webp" alt="准确描述图片内容">
  <figcaption><strong>图 1。</strong>图片说明或来源。</figcaption>
</figure>
```

- 图片会自动支持点击放大，不要给文章图片外包 `<a>`。
- 本地图片放在 `assets/images/`，文件名使用小写英文、数字和连字符。
- 始终填写有意义的 `alt` 和 `figcaption`。

## 视频

```html
<figure>
  <video controls preload="metadata" playsinline src="assets/videos/example.mp4"></video>
  <figcaption>视频内容说明。</figcaption>
</figure>
```

## 列表与代码

```html
<ul>
  <li>无序列表项。</li>
</ul>

<ol>
  <li>有序列表项。</li>
</ol>

<p>行内代码写成 <code>example()</code>。</p>

<pre><code>&lt;div&gt;示例代码&lt;/div&gt;</code></pre>
```

代码中的 `<`、`>` 和 `&` 必须转义。

## 表格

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

## 翻译说明与来源

页头栏目说明：

```html
<p class="post-eyebrow">栏目或来源 · 文章类型</p>
```

翻译说明：

```html
<aside class="translation-note">说明翻译方式、术语处理、素材来源和原文链接。</aside>
```

文末来源：

```html
<p class="source-note">原文：<a href="SOURCE_URL">文章标题</a>，作者，日期。</p>
```

把 `SOURCE_URL` 替换为用户提供的实际原文地址；不要凭空补写链接。

## 文章目录

模板中固定使用：

```html
<details class="article-toc" open>
  <summary>文章目录</summary>
  <ol>
<!-- TOC:START -->
<!-- TOC:END -->
  </ol>
</details>
```

修改正文的 `<h2 id="...">` 后运行 `scripts/sync_toc.py`，由脚本生成目录，不要手工维护两份标题。

## 常见错误

- 为某篇文章单独写 `<style>` 或 `style="..."`。
- 给 `<h2>` 使用重复、中文空格或不易引用的 `id`。
- 删除 `.post-share` 或调换底部两个脚本的顺序。
- 把本地图片直接放在文章目录根下，而不是 `assets/images/`。
- 用 Markdown 语法代替 HTML，导致页面原样显示 `**`、`##` 或链接语法。
- 把文章图片包进 `<a>`，使点击行为与公共图片放大功能冲突。
- 在文章中额外加载第三方统计、追踪或分享 SDK。
