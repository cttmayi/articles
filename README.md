# 我的 HTML 文章站

这是一个直接由 GitHub Pages 发布的静态文章站。文章样式、模板、交互和规范统一由 `skills/html-article/` 提供，站点不再保存第二份副本。

## 项目结构

```text
skills/html-article/     # 唯一的文章模板、公共样式、脚本和规范
posts/                   # 站点文章
assets/images/           # 文章图片
assets/videos/           # 文章视频
scripts/new_post.py      # 使用 Skill 模板创建站点文章并更新首页
scripts/check_posts.py   # 校验首页、关于页、文章和 Skill 资源路径
index.html               # 文章列表
about.html               # 关于页
```

## 新建文章

```bash
python3 scripts/new_post.py "文章标题" english-url-slug --description "一句话摘要"
```

例如：

```bash
python3 scripts/new_post.py "我为什么写 HTML 文章" why-html --description "记录选择原生 HTML 写作的原因。"
```

脚本会读取 `skills/html-article/templates/article.html`，创建 `posts/why-html.html`，并把文章卡片放到 `index.html` 最上方。

修改正文标题后同步左侧目录：

```bash
python3 skills/html-article/scripts/sync_toc.py posts/why-html.html
```

站点文章统一引用 `skills/html-article/assets/` 中的公共样式和脚本：

- 首页、关于页：`skills/html-article/assets/style.css?v=...`
- 文章页：`../skills/html-article/assets/style.css?v=...`
- 文章图片：`../assets/images/...`
- 文章视频：`../assets/videos/...`

## 修改公共样式或交互

只修改 `skills/html-article/` 内的公共资源，不要恢复 `assets/style.css`、`assets/share.js` 或 `assets/vendor/qrcode.js` 等旧副本。

如果修改了公共样式，需要同步更新所有页面、`scripts/new_post.py` 和 `skills/html-article/scripts/new_article.py` 中的 `style.css?v=` 版本号，避免 GitHub Pages 继续使用旧缓存。

## 校验

```bash
python3 scripts/check_posts.py
```

站点检查会调用 Skill 自带的 `validate_article.py` 检查每篇文章，并额外验证首页、关于页、全站导航、Skill 文件完整性，以及旧的重复资源是否被误恢复。

第一次使用仓库时启用本地提交前检查：

```bash
git config core.hooksPath .githooks
```

GitHub Actions 也会在推送后运行同一项检查。

## 本地预览

```bash
python3 -m http.server 8000
```

打开 `http://127.0.0.1:8000/`。

## 发布到 GitHub Pages

仓库地址：<https://github.com/cttmayi/articles>

Pages 设置为从 `main` 分支根目录发布：

```text
https://cttmayi.github.io/articles/
```

新建或修改文章后：

```bash
python3 scripts/check_posts.py
git add .
git commit -m "Add a new article"
git push
```

GitHub Pages 通常会在几十秒到几分钟内自动更新。
