# MP3 标签编辑器 - AI 驱动的音乐元数据工具

[![Python](https://img.shields.io/badge/Python-3.7%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![AI](https://img.shields.io/badge/AI-Gemini%20API-purple.svg)](https://aistudio.google.com)

> **智能 MP3 ID3 标签编辑器**，使用 **AI 技术**自动为您的音乐库添加完整的元数据、歌词和专辑封面。

[**English**](README.md) | [**中文说明**](README_CN.md)

---

## ✨ 功能特性

### 🤖 AI 驱动（新功能！）
- 使用 Google Gemini API **智能提取元数据**
- **智能歌手格式化**，自动处理合唱（如："歌手1, 歌手2"）
- **自动识别上下文**（电影主题曲、电视剧原声等）
- AI **直接提供完整歌词**
- **自动重试机制**，应对 API 过载情况

### 🎵 传统方法
- **智能文件名解析**，支持多种格式
- **音频指纹识别**（Acoustid API）
- **MusicBrainz 集成**，获取全面元数据
- **多源歌词获取**（网易云、Genius 等）
- **专辑封面下载**，多策略回退机制
- **人工审核模式**，确认和编辑功能

### 📝 ID3v2.3 支持
- **标准帧**：TIT2, TPE1, TALB, TDRC, TCON, TRCK
- **扩展帧**：COMM（备注）、USLT（歌词）、APIC（封面）
- **UTF-16 编码**，确保最大兼容性
- **批量处理**整个目录

---

## 🚀 快速开始

### 安装

```bash
# 克隆仓库
git clone https://github.com/yourusername/mp3-labeler.git
cd mp3-labeler

# 创建虚拟环境（推荐）
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 基本使用

```bash
# 处理当前目录所有 MP3 文件（交互模式）
python mp3_labeler.py

# 处理指定目录
python mp3_labeler.py -d /path/to/music

# 自动模式（跳过确认）
python mp3_labeler.py --auto

# 禁用 AI 功能
python mp3_labeler.py --no-ai
```

### AI 配置（可选但推荐）

```bash
# 运行配置向导
python config_handler.py

# 按照提示获取免费的 Gemini API Key
# 访问：https://aistudio.google.com/app/apikey
```

---

## 📖 支持的文件名格式

- `歌手-歌名.mp3`（推荐）
  - 示例：`陈奕迅-十年.mp3`
- `歌手-歌名(备注).mp3`
  - 示例：`陈奕迅-稳稳的幸福(电影《xxx》主题曲).mp3`
- 多歌手：`歌手1、歌手2-歌名.mp3`
  - 示例：`张靓颖、韩庚-有多少爱可以重来.mp3`

**注意**：括号内容会自动写入 ID3 备注字段（COMM）。

---

## 🔄 处理流程

```
文件名解析
    ↓
音频指纹识别（如需要）
    ↓
🤖 AI 元数据获取（优先）
 或  ↓
传统 API（回退）
    ↓
专辑封面搜索（多策略）
    ↓
人工确认（如启用）
    ↓
写入 ID3v2.3 标签
```

### AI 模式 vs 传统模式对比

| 功能 | AI 模式 | 传统模式 |
|------|---------|----------|
| **元数据准确性** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **歌词质量** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **歌手格式化** | ✅ 自动 | ❌ 手动 |
| **上下文识别** | ✅ 是 | ❌ 否 |
| **速度** | 中等 | 快 |
| **费用** | 有免费额度 | 免费 |
| **离线使用** | ❌ 否 | ❌ 否 |

---

## 🛠️ 高级用法

### 命令行选项

```bash
# 交互模式（带确认）
python mp3_labeler.py

# 自动模式（无确认）
python mp3_labeler.py --auto

# 处理指定目录
python mp3_labeler.py -d /path/to/music

# 处理单个文件
python mp3_labeler.py -f song.mp3

# 强制重新处理已有标签的文件
python mp3_labeler.py --force

# 禁用 AI 功能
python mp3_labeler.py --no-ai

# 组合选项
python mp3_labeler.py -d ~/Music --auto --force
```

### 测试各个模块

```bash
# 测试 AI 元数据获取
python ai_metadata_fetcher.py "歌名" "歌手"

# 测试文件名解析
python filename_parser.py

# 测试音频指纹识别
python audio_fingerprint.py song.mp3

# 测试元数据获取
python metadata_fetcher.py "歌名" "歌手"

# 测试歌词获取
python lyrics_fetcher.py "歌名" "歌手"

# 测试 ID3 处理
python id3_handler.py song.mp3
```

---

## 📊 项目结构

```
mp3-labeler/
├── mp3_labeler.py              # 主程序
├── ai_metadata_fetcher.py      # AI 元数据模块（新！）
├── config_handler.py            # 配置管理器（新！）
├── metadata_fetcher.py          # MusicBrainz API
├── lyrics_fetcher.py            # 歌词获取
├── filename_parser.py           # 文件名解析
├── audio_fingerprint.py         # Acoustid 指纹识别
├── id3_handler.py               # ID3 标签读写
├── human_review.py              # 交互式审核
├── config.example.json          # 配置模板
├── requirements.txt             # 依赖包
├── README.md                    # 英文文档
└── README_CN.md                 # 中文文档（本文件）
```

---

## 🔧 配置

### AI API 设置

1. **获取 Gemini API Key**（免费）：
   - 访问：https://aistudio.google.com/app/apikey
   - 创建新项目
   - 生成 API Key
   - 运行：`python config_handler.py`
   - 粘贴您的 API Key

2. **配置文件**（`config.json`）：
   ```json
   {
     "gemini_api_key": "您的API密钥",
     "gemini_enabled": true,
     "gemini_model": "gemini-2.5-flash"
   }
   ```

**安全提示**：`config.json` 已自动添加到 `.gitignore`，不会上传到 GitHub。

---

## 📋 ID3 标签字段映射

| ID3v2.3 帧 | 含义 | 示例 |
|-----------|------|------|
| TIT2 | 歌曲标题 | 把悲伤留给自己 |
| TPE1 | 歌手 | 陈升 |
| TALB | 专辑 | 私奔 |
| TDRC | 年份 | 1994 |
| TCON | 音乐风格 | Mandopop |
| TRCK | 音轨号 | 03 |
| COMM | 备注 | 电影《xxx》主题曲 |
| USLT | 歌词 | [非同步歌词] |
| APIC | 专辑封面 | [JPEG/PNG 图片] |

---

## ⚠️ 重要提示

### 隐私与安全
- ✅ `config.json` 已排除在版本控制之外
- ✅ API Key 永远不会被共享或上传
- ✅ 所有网络请求使用 HTTPS

### API 限制
- **Gemini API**：每分钟 15 次请求（免费版）
- **MusicBrainz**：每秒 1 次请求
- **Acoustid**：有速率限制

### 最佳实践
1. **批量处理前先备份**文件
2. **先用少量文件测试**，使用交互模式
3. **验证结果后再使用** `--auto` 模式
4. **处理完成后查看 AI 统计**，监控成功率

---

## ❓ 常见问题

### Q：AI 返回 503 错误？

**A**：这是正常的 API 过载情况。工具会自动重试最多 3 次，采用指数退避策略（2秒、4秒、6秒）。

### Q：找不到专辑封面？

**A**：某些专辑（特别是现场表演、综艺节目）可能未收录在 MusicBrainz 中。您可以：
- 使用 MP3tag 软件手动添加封面
- 使用 AI 提供的搜索关键词在网上搜索
- 处理完成后再单独添加封面

### Q：如何禁用 AI？

**A**：使用 `--no-ai` 参数或在 `config.json` 中设置 `"gemini_enabled": false`。

### Q：AI 提供的元数据不准确？

**A**：
- 使用交互模式，在写入前编辑
- 使用 `--no-ai` 回退到传统方法
- 提供更准确的歌手和歌名信息

### Q：可以离线使用吗？

**A**：不可以。本工具需要网络连接：
- AI API 请求
- MusicBrainz 元数据
- 歌词获取
- 封面图片下载

---

## 🤝 贡献

欢迎贡献！请随时提交问题和拉取请求。

### 可以贡献的方向
- 添加新的歌词源
- 支持更多音频格式（FLAC、M4A 等）
- 添加其他元数据提供商
- 改进用户界面
- 完善文档

---

## 📜 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件。

---

## 🙏 致谢

- **Google Gemini API** 提供 AI 驱动的元数据提取
- **MusicBrainz** 提供全面的音乐数据库
- **Acoustid** 提供音频指纹识别
- **Mutagen** 提供 ID3 标签处理

---

## 📝 更新日志

### v2.0.0 (2025-01-07)
- ✨ **新功能**：使用 Gemini API 的 AI 元数据获取
- ✨ **新功能**：合唱歌曲的智能歌手格式化
- ✨ **新功能**：自动上下文识别（电影主题曲等）
- ✨ **新功能**：配置管理系统
- ✨ **新功能**：API 失败的自动重试机制
- ✨ **新功能**：多策略专辑封面搜索
- 📝 文档改进
- 🐛 Bug 修复和性能改进

### v1.0.0 (2025-01-05)
- ✅ 初始版本发布
- ✅ 文件名解析
- ✅ 音频指纹识别
- ✅ MusicBrainz 集成
- ✅ 歌词获取
- ✅ ID3v2.3 标签写入
- ✅ 人工审核模式

---

## 📧 联系方式

如有问题、建议或反馈：
- 在 GitHub 上提交 issue
- 查看 [英文文档](README.md)

---

## 🌟 支持

如果这个项目对您有帮助，请给它一个 ⭐ Star！

<div align="center">

用 ❤️ 制作

</div>
