# 我的 HTML 文章站

这是一个不依赖构建工具的静态站点，可以直接发布到 GitHub Pages。

## 写作方法

1. 复制 `posts/hello-world.html`，重命名为新文章的文件名。
2. 修改文章标题、日期和正文。
3. 打开 `index.html`，复制一张 `<article class="post-card">` 卡片，并修改链接和摘要。

图片可以放在 `assets/` 目录，例如 `assets/first-photo.jpg`。在 `posts/` 目录里的文章使用 `../assets/first-photo.jpg` 引用它。

## 发布到 GitHub Pages

### 1. 在 GitHub 创建仓库

登录 GitHub，点击右上角的加号，选择 **New repository**。

仓库名可以取 `articles`，可见性选择 **Public**。不要勾选添加 README、`.gitignore` 或 License。点击 **Create repository**。

### 2. 把当前目录推送到仓库

把下面命令里的 `你的用户名` 换成实际的 GitHub 用户名：

```bash
git init -b main
git add .
git commit -m "Initial site"
git remote add origin https://github.com/你的用户名/articles.git
git push -u origin main
```

如果 `git commit` 提示没有配置姓名和邮箱，先执行：

```bash
git config user.name "你的名字"
git config user.email "你的邮箱"
```

### 3. 开启 GitHub Pages

打开仓库页面，依次进入 **Settings → Pages**。在 **Build and deployment** 下：

- **Source** 选择 **Deploy from a branch**
- **Branch** 选择 `main`
- 目录选择 `/ (root)`
- 点击 **Save**

等待一两分钟后，页面会显示站点地址。普通仓库的地址通常是：

```text
https://你的用户名.github.io/articles/
```

如果仓库名是 `你的用户名.github.io`，地址则是 `https://你的用户名.github.io/`。

## 日常更新

新建或修改文章后，在项目目录运行：

```bash
git add .
git commit -m "Add a new article"
git push
```

GitHub Pages 会自动重新发布，通常需要几十秒到几分钟。
