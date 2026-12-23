# 我的 HTML 文章站

这是一个不依赖构建工具的静态站点，可以直接发布到 GitHub Pages。

## 新建文章

先阅读 [文章样式规范](STYLE_GUIDE.md)，然后使用脚本新建文章：

```bash
python3 scripts/new_post.py "文章标题" english-url-slug --description "一句话摘要"
```

例如：

```bash
python3 scripts/new_post.py "我为什么写 HTML 文章" why-html --description "记录选择原生 HTML 写作的原因。"
```

脚本会创建 `posts/why-html.html`，并把文章卡片放到 `index.html` 最上方。打开新文件，把模板正文替换成自己的内容即可。

图片放在 `assets/images/`，在文章中用 `../assets/images/图片文件名.webp` 引用。

写完或修改文章后运行：

```bash
python3 scripts/check_posts.py
```

第一次使用仓库时启用本地提交前检查：

```bash
git config core.hooksPath .githooks
```

启用后，每次 `git commit` 都会自动检查文章结构、样式、链接和首页卡片。GitHub 上的 `Check posts` 工作流也会在推送后执行同样的检查。

## 发布到 GitHub Pages

仓库地址：<https://github.com/cttmayi/articles>

如果 Pages 还没有开启，在仓库中依次进入 **Settings → Pages**。在 **Build and deployment** 下：

- **Source** 选择 **Deploy from a branch**
- **Branch** 选择 `main`
- 目录选择 `/ (root)`
- 点击 **Save**

等待一两分钟后，站点会发布到：

```text
https://cttmayi.github.io/articles/
```

## 日常更新

新建或修改文章后，在项目目录运行：

```bash
git add .
git commit -m "Add a new article"
git push
```

GitHub Pages 会自动重新发布，通常需要几十秒到几分钟。
