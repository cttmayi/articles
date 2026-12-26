---
name: html-article
description: >-
  Create polished, publish-ready Chinese long-form HTML articles in a warm
  editorial style with a left-hand table of contents, responsive layout,
  image lightbox, link sharing, and QR codes. Use when the user asks to write
  or convert an article to HTML, build a standalone article page, or generate
  a reusable static HTML article package. Triggers: HTML 文章, 写文章, 排版文章,
  独立文章页, 静态文章站, 文章转 HTML.
---

# HTML Article

Produce a complete, self-contained HTML article package that follows one consistent editorial system. Keep visual and interactive behavior in shared files instead of copying styles or scripts into individual articles.

This skill is self-contained. Every template, script, stylesheet, interaction script, QR library, and instruction it uses lives inside this skill directory. Do not depend on another website, repository, or external style guide when generating an article.

## Outcomes

The finished article has:

- Semantic, readable HTML with one `<h1>` and clear `<h2>`/`<h3>` hierarchy.
- A responsive reading layout with a left sticky table of contents on desktop and a collapsible TOC above the article on narrow screens.
- Warm paper background, serif display headings, restrained orange accent, figure cards, and comfortable reading measure.
- Click-to-enlarge images with keyboard navigation on desktop and swipe navigation on mobile.
- Local link sharing, copy-link feedback, and a locally generated QR code.
- No external scripts, trackers, remote fonts, or per-article custom styling.

## Generate the Package

Run the bundled generator from this skill directory. The only path written outside the skill directory is the output directory chosen by the user:

```bash
python3 scripts/new_article.py \
  --output ./my-article \
  --title "文章标题" \
  --description "用一两句话说明文章内容" \
  --date 2026-12-26
```

This creates:

```text
my-article/
  index.html
  assets/style.css
  assets/share.js
  assets/vendor/qrcode.js
  assets/images/
  assets/videos/
```

Use the bundled template as a base; fill the content without replacing the common structure, share block, or script order.

## Writing and HTML Rules

1. Put the article title in both `<title>` and the single `<h1>`. Keep `meta description` and the visible summary aligned.
2. Use `<h2>` for major sections and `<h3>` for subsections. Do not skip levels for visual effect.
3. Give each TOC target a stable, unique `id`, preferably lowercase English with hyphens, such as `id="how-it-works"`.
4. Place the TOC inside `<details class="article-toc" open>` and the article inside `<article class="post">`, both within `.post-layout`. Add `has-toc` to `<body>`.
5. After adding or renaming headings, regenerate the TOC:

   ```bash
   python3 scripts/sync_toc.py ./my-article/index.html
   ```

   The script replaces content between `<!-- TOC:START -->` and `<!-- TOC:END -->` from the page's `<h2 id="...">` headings.
6. Use only the shared components in `references/components.md`: summary line, blockquote, figure, video figure, code block, list, table wrapper, translation note, source note, and share block.
7. Never add `<style>` tags, inline `style="..."` attributes, one-off CSS classes, inline event handlers, or extra script tags.
8. Put local images under `assets/images/` and local videos under `assets/videos/`. Every image needs meaningful `alt` text and a figure caption. Prefer WebP or compressed PNG/JPG.
9. Do not wrap an article image in a link. Images inside `.post` become zoomable automatically through the common script; wrap only videos or non-article thumbnails when a link is intentional.
10. Do not invent facts, sources, quotations, authors, dates, or links. Preserve attribution and clearly label translations, adaptations, and quoted original text.
11. Keep sharing local and privacy-preserving: no analytics, tracking pixels, WeChat SDK, or third-party share endpoints.

## Authoring Workflow

1. Choose the output directory requested by the user, or a short kebab-case directory name when none is given.
2. Build an outline from the source material. Choose meaningful heading `id` values before drafting the body.
3. Create or open the HTML page and keep the head, header, TOC/article layout, share footer, and script tags intact.
4. Write the body using the approved semantic components. Use `references/components.md` when you need exact markup.
5. Regenerate the TOC with `sync_toc.py`.
6. Run validation:

   ```bash
   python3 scripts/validate_article.py ./my-article/index.html
   ```

7. Preview over HTTP and inspect both wide and narrow layouts:

   ```bash
   python3 -m http.server 8000 --directory ./my-article
   ```

   Verify TOC jumps, image enlargement (click, arrow keys, `Esc`, mobile swipe), copy-link feedback, and QR rendering.
8. Report the generated path, changed files, validation result, and preview command. Do not publish, commit, or push unless the user explicitly asks.

## Editing Existing Content

- Replace prose inside existing semantic tags; do not restyle components.
- When importing from Markdown, convert headings, lists, quotes, code fences, tables, images, and captions to the matching HTML components. Do not leave Markdown syntax visible.
- When an image or video is missing locally, state that instead of substituting a random remote URL.
- For translated articles, use `.translation-note` near the header, `.original-text` inside quoted blocks when useful, and `.source-note` at the end.
- If the user explicitly asks for a short note without a TOC, remove the TOC block and `has-toc` together; otherwise keep the TOC for structured articles.

## Validation Checklist

Before returning the article, confirm:

- One non-empty `<h1>` and one non-empty `meta description`.
- All TOC links resolve to unique IDs and match the current `<h2>` headings.
- No inline styles, `<style>` blocks, duplicate IDs, or unexpected scripts.
- All local links, images, and videos exist at their declared relative paths.
- Images have alt text; figures have captions; tables are wrapped for narrow screens.
- The share block appears once and loads `assets/vendor/qrcode.js` followed by `assets/share.js`.
- `validate_article.py` exits successfully.
