# GitHub 上传指南

本文档提供详细的步骤说明，帮助您将 mp3-labeler 项目上传到 GitHub。

---

## ✅ 上传前检查清单

### 1. 确认敏感信息已保护

```bash
# 检查 .gitignore 是否包含敏感文件
cat .gitignore

# 应该包含以下内容：
# config.json
# .env
# memory.md
# *.mp3
# *.lrc
# venv/
```

### 2. 确认必要文件已创建

- ✅ `README.md` - 英文文档
- ✅ `README_CN.md` - 中文文档
- ✅ `LICENSE` - MIT 许可证
- ✅ `config.example.json` - 配置模板
- ✅ `requirements.txt` - 依赖列表

### 3. 测试代码语法

```bash
# 检查所有 Python 文件语法
python3 -m py_compile *.py
```

---

## 📤 上传步骤

### 步骤 1：在 GitHub 创建新仓库

1. 访问 https://github.com/new
2. 填写仓库信息：
   - **Repository name**: `mp3-labeler`
   - **Description**: `AI-Powered Music Metadata Tool - Automatic MP3 ID3 tag editor with lyrics and album cover support`
   - **Visibility**: Public（或 Private，根据您的需求）
   - **⚠️ 不要勾选**：
     - ❌ Add a README file（我们已经有了）
     - ❌ Add .gitignore（我们已经有了）
     - ❌ Choose a license（我们已经有了）

3. 点击 **Create repository**

### 步骤 2：初始化本地 Git 仓库

```bash
# 如果还没有初始化 git
cd /Users/liubin/Documents/Claude-Code/mp3-labeler
git init
```

### 步骤 3：添加所有文件到 Git

```bash
# 添加所有文件
git add .

# 查看将要提交的文件
git status

# 确认没有敏感文件被添加（如 config.json）
```

### 步骤 4：创建首次提交

```bash
# 创建提交
git commit -m "Initial commit: AI-Powered MP3 Labeler v2.0.0

Features:
- AI metadata retrieval using Gemini API
- Intelligent artist formatting
- Multi-strategy album cover search
- Automatic lyrics fetching
- ID3v2.3 tag support
- Batch processing capability"
```

### 步骤 5：关联远程仓库

**替换以下命令中的 `YOUR_USERNAME` 为您的 GitHub 用户名：**

```bash
# 添加远程仓库
git remote add origin https://github.com/YOUR_USERNAME/mp3-labeler.git

# 验证远程仓库
git remote -v
```

### 步骤 6：推送到 GitHub

```bash
# 推送到主分支
git push -u origin main
```

**如果遇到错误**，尝试：

```bash
# 重命名分支为 main（如果当前是 master）
git branch -M main

# 再次推送
git push -u origin main
```

---

## 🎯 上传后操作

### 1. 验证上传成功

访问您的仓库：`https://github.com/YOUR_USERNAME/mp3-labeler`

检查：
- ✅ README.md 正确显示
- ✅ 中文文档链接可访问
- ✅ LICENSE 文件存在
- ✅ 所有源代码文件都已上传

### 2. 检查敏感文件

**重要**：确认 `config.json` 没有被上传！

```bash
# 在 GitHub 仓库中，这些文件应该不存在：
# - config.json
# - .env
# - memory.md
# - 任何 .mp3 文件
# - venv/ 目录
```

如果发现敏感文件被上传了：

```bash
# 从 Git 历史中删除（需要强制推送）
git rm --cached config.json
git commit --amend -m "Initial commit: AI-Powered MP3 Labeler v2.0.0"
git push -f origin main
```

### 3. 配置仓库设置

访问：`https://github.com/YOUR_USERNAME/mp3-labeler/settings`

**推荐设置**：

1. **Topics**（标签）：
   - `mp3`
   - `id3`
   - `music-metadata`
   - `ai`
   - `gemini-api`
   - `python`
   - `music-library`
   - `audio-processing`
   - `lyrics`
   - `album-art`

2. **Description**（描述）：
   ```
   AI-Powered Music Metadata Tool - Automatically enrich your MP3 files with complete ID3 tags, lyrics, and album covers using Google Gemini API
   ```

3. **Website**（可选）：
   - 如果您有个人博客或项目主页

### 4. 添加 About 部分

在仓库首页右侧的 "About" 部分：
- 添加简短描述
- 选择语言：Python
- 添加 Topics

---

## 📝 更新 README.md

在 README.md 中替换以下内容：

### 1. 替换仓库 URL

找到这行：
```markdown
git clone https://github.com/yourusername/mp3-labeler.git
```

替换为：
```markdown
git clone https://github.com/YOUR_USERNAME/mp3-labeler.git
```

### 2. 替换作者信息

找到这行：
```markdown
Made with ❤️ by [Your Name]
```

替换为：
```markdown
Made with ❤️ by YOUR_NAME
```

### 3. 提交更新

```bash
git add README.md README_CN.md
git commit -m "Update repository URLs"
git push origin main
```

---

## 🎉 完成后

您的项目应该已经成功上传到 GitHub！

现在您可以：

1. **分享链接**：
   ```
   https://github.com/YOUR_USERNAME/mp3-labeler
   ```

2. **创建 Release**（可选）：
   - 访问：https://github.com/YOUR_USERNAME/mp3-labeler/releases/new
   - Tag: `v2.0.0`
   - Title: `v2.0.0 - AI-Powered MP3 Labeler`
   - Description: 复制 Changelog 内容

3. **添加徽章**（可选）：
   - GitHub Stars 徽章
   - Forks 徽章
   - Issues 徽章

---

## 📊 检查清单总结

### 上传前
- [ ] .gitignore 包含所有敏感文件
- [ ] README.md 和 README_CN.md 已创建
- [ ] LICENSE 文件已创建
- [ ] 所有 Python 文件语法正确
- [ ] config.json 不在待提交列表中

### 上传后
- [ ] 仓库页面正常显示
- [ ] README.md 正确渲染
- [ ] 中文文档链接可访问
- [ ] 没有敏感文件被上传
- [ ] Topics 和描述已设置

---

## 🆘 常见问题

### Q：推送时提示 "failed to push"

**A**：
```bash
# 如果提示仓库不存在
git remote -v  # 检查远程仓库 URL

# 如果 URL 错误，删除后重新添加
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/mp3-labeler.git

# 再次推送
git push -u origin main
```

### Q：提示 "src refspec main does not match any"

**A**：
```bash
# 查看当前分支
git branch

# 如果是 master 分支，改名为 main
git branch -M main
git push -u origin main
```

### Q：推送时需要认证

**A**：
- 使用 GitHub Personal Access Token（推荐）
- 或使用 SSH 密钥

**创建 Token**：
1. 访问：https://github.com/settings/tokens
2. 点击 "Generate new token" → "Generate new token (classic)"
3. 选择 `repo` 权限
4. 生成并复制 token
5. 推送时输入：
   - Username: YOUR_USERNAME
   - Password: ghp_YOUR_TOKEN_HERE

---

## ✨ 成功上传后的后续工作

1. **通知用户**：分享项目链接
2. **写博客**：介绍这个工具的使用
3. **收集反馈**：通过 Issues 了解用户需求
4. **持续改进**：根据反馈优化功能

---

**祝您上传顺利！** 🎉

如有问题，请随时告诉我。
