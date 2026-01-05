# MP3音乐标签规范化工具

自动修复和规范化MP3文件的ID3标签信息。

## 功能特性

- ✅ **智能文件名识别**：从文件名提取歌曲信息（支持多种格式）
- ✅ **音频指纹识别**：使用Acoustid API进行音频指纹匹配
- ✅ **在线元数据获取**：从MusicBrainz获取完整的专辑、歌手、风格等信息
- ✅ **歌词获取**：自动搜索并下载歌词（支持LRC格式）
- ✅ **专辑封面**：自动下载并嵌入专辑封面图片（APIC帧）
- ✅ **人工审核机制**：无法自动识别时提供交互式确认界面
- ✅ **ID3v2.3标准**：使用UTF-16编码，确保兼容性
- ✅ **批量处理**：一次性处理整个目录下的所有MP3文件

## 文件名格式支持

- `歌手-歌名` （如：`陈奕迅-十年.mp3`）
- `歌名-歌手` （如：`十年-陈奕迅.mp3`）
- `数字. 歌名` （如：`01. 等你等到我心痛.mp3`）
- `数字. 歌手-歌名` （如：`01. 张学友-吻别.mp3`）
- 纯歌名或其他格式

## 安装

### 1. 克隆项目

```bash
git clone <your-repo-url>
cd mp3-labeler
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 依赖说明

- `mutagen`：ID3标签读写
- `pyacoustid`：音频指纹识别
- `musicbrainzngs`：MusicBrainz API
- `requests`：HTTP请求
- `lyricsgenius`：歌词获取
- `tqdm`：进度显示

## 使用方法

### 处理当前目录的所有MP3文件

```bash
python mp3_labeler.py
```

### 处理指定目录

```bash
python mp3_labeler.py -d /path/to/music
```

### 处理单个文件

```bash
python mp3_labeler.py -f song.mp3
```

### 自动模式（跳过人工确认）

```bash
python mp3_labeler.py -d /path/to/music --auto
```

## 工作流程

```
1. 从文件名提取歌曲信息
   ↓
2. 如果置信度低，使用音频指纹识别
   ↓
3. 从MusicBrainz获取完整元数据（专辑、年份、风格等）
   ↓
4. 从网络获取歌词
   ↓
5. 下载专辑封面图片
   ↓
6. 人工确认（自动模式跳过此步骤）
   ↓
7. 写入ID3v2.3标签（UTF-16编码，包含APIC封面帧）
```

## 处理策略

### 优先级顺序

1. **文件名解析**：首先尝试从文件名提取信息
2. **音频指纹**：文件名无法确定时，使用音频指纹识别
3. **人工审核**：自动识别失败时，提供交互式确认
4. **手动输入**：用户可手动输入正确的歌曲信息

### 元数据选择

- **专辑版本**：自动选择最早的发行版本
- **音乐风格**：从MusicBrainz获取标准分类
- **歌词**：优先获取带时间轴的LRC格式

## 测试各模块

### 测试文件名解析

```bash
python filename_parser.py
```

### 测试音频指纹识别

```bash
python audio_fingerprint.py /path/to/song.mp3
```

### 测试元数据获取

```bash
python metadata_fetcher.py "十年" "陈奕迅"
```

### 测试歌词获取

```bash
python lyrics_fetcher.py "十年" "陈奕迅"
```

### 测试ID3标签读写

```bash
python id3_handler.py /path/to/song.mp3
```

## 项目结构

```
mp3-labeler/
├── mp3_labeler.py          # 主程序
├── filename_parser.py      # 文件名解析模块
├── audio_fingerprint.py    # 音频指纹识别模块
├── metadata_fetcher.py     # 元数据获取模块
├── lyrics_fetcher.py       # 歌词获取模块
├── id3_handler.py          # ID3标签读写模块
├── human_review.py         # 人工审核交互模块
├── requirements.txt        # 依赖包列表
└── README.md               # 使用说明
```

## ID3标签字段映射

| ID3v2.3帧 | 含义 | 示例 |
|-----------|------|------|
| TIT2 | 歌曲标题 | 十年 |
| TPE1 | 歌手 | 陈奕迅 |
| TALB | 专辑 | 黑·白·灰 |
| TCON | 音乐风格 | 流行 |
| TDRC | 年份 | 2003 |
| TRCK | 音轨号 | 01 |
| USLT | 歌词 | 歌词文本 |
| APIC | 专辑封面 | 图片数据（JPEG/PNG） |

## 注意事项

1. **网络连接**：需要联网以获取元数据和歌词
2. **API限制**：MusicBrainz和Acoustid有请求频率限制
3. **备份建议**：处理前建议备份原始文件
4. **编码问题**：工具会自动修复乱码的ID3标签

## 常见问题

### Q: 音频指纹识别失败怎么办？

A: 可能的原因：
- 音频质量太低
- 歌曲太冷门，数据库中没有
- 网络连接问题

解决方案：
- 使用人工确认模式
- 手动输入歌曲信息

### Q: 如何处理已有的ID3标签？

A: 工具会跳过已有有效标签的文件。如果想重新处理，需要先删除原有标签。

### Q: 歌词获取失败怎么办？

A: 可能是歌曲太新或太冷门。可以手动下载歌词文件（.lrc）并放在同目录下。

## 开发说明

### 添加新的歌词源

在 `lyrics_fetcher.py` 中添加新的 `_fetch_from_xxx` 方法。

### 添加新的元数据源

在 `metadata_fetcher.py` 中扩展 `search_metadata` 方法。

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

## 更新日志

### v1.0.0 (2025-01-05)
- ✨ 初始版本发布
- ✅ 支持文件名解析
- ✅ 支持音频指纹识别
- ✅ 支持MusicBrainz元数据获取
- ✅ 支持歌词下载
- ✅ 支持ID3v2.3标签写入
- ✅ 支持人工审核
