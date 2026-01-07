# MP3 Labeler - AI-Powered Music Metadata Tool

[![Python](https://img.shields.io/badge/Python-3.7%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![AI](https://img.shields.io/badge/AI-Gemini%20API-purple.svg)](https://aistudio.google.com)

> **Intelligent MP3 ID3 tag editor** that automatically enriches your music library with complete metadata, lyrics, and album covers using **AI technology**.

[**English**](README.md) | [**中文说明**](README_CN.md)

---

## ✨ Features

### 🤖 AI-Powered (New!)
- **Smart metadata extraction** using Google Gemini API
- **Intelligent artist formatting** for collaborations (e.g., "Artist1, Artist2")
- **Automatic context detection** (movie themes, TV soundtracks, etc.)
- **Complete lyrics** provided directly by AI
- **Auto-retry mechanism** for API overload situations

### 🎵 Traditional Methods
- **Smart filename parsing** with multiple format support
- **Audio fingerprinting** via Acoustid API
- **MusicBrainz integration** for comprehensive metadata
- **Multi-source lyrics** fetching (NetEase, Genius, etc.)
- **Album cover download** with multi-strategy fallback
- **Human review mode** for confirmation and editing

### 📝 ID3v2.3 Support
- **Standard frames**: TIT2, TPE1, TALB, TDRC, TCON, TRCK
- **Extended frames**: COMM (comments), USLT (lyrics), APIC (cover art)
- **UTF-16 encoding** for maximum compatibility
- **Batch processing** for entire directories

---

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/mp3-labeler.git
cd mp3-labeler

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Basic Usage

```bash
# Process all MP3 files in current directory (interactive mode)
python mp3_labeler.py

# Process specific directory
python mp3_labeler.py -d /path/to/music

# Auto mode (skip confirmation)
python mp3_labeler.py --auto

# Disable AI features
python mp3_labeler.py --no-ai
```

### AI Configuration (Optional but Recommended)

```bash
# Run configuration wizard
python config_handler.py

# Follow the prompts to get your free Gemini API key
# Visit: https://aistudio.google.com/app/apikey
```

---

## 📖 Supported Filename Formats

- `Artist-Title.mp3` (Recommended)
  - Example: `陈奕迅-十年.mp3`
- `Artist-Title(Comment).mp3`
  - Example: `陈奕迅-稳稳的幸福(电影《xxx》主题曲).mp3`
- Multiple artists: `Artist1、Artist2-Title.mp3`
  - Example: `张靓颖、韩庚-有多少爱可以重来.mp3`

**Note**: Content in parentheses is automatically written to the ID3 Comment field.

---

## 🔄 Workflow

```
Filename Parsing
        ↓
Audio Fingerprinting (if needed)
        ↓
🤖 AI Metadata Retrieval (Preferred)
   OR  ↓
Traditional APIs (Fallback)
        ↓
Album Cover Search (Multi-Strategy)
        ↓
Human Confirmation (if enabled)
        ↓
Write ID3v2.3 Tags
```

### AI vs Traditional Mode

| Feature | AI Mode | Traditional Mode |
|---------|---------|------------------|
| **Metadata Accuracy** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Lyrics Quality** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Artist Formatting** | ✅ Auto | ❌ Manual |
| **Context Detection** | ✅ Yes | ❌ No |
| **Speed** | Medium | Fast |
| **Cost** | Free tier available | Free |
| **Offline Capability** | ❌ No | ❌ No |

---

## 🛠️ Advanced Usage

### Command Line Options

```bash
# Interactive mode with confirmation
python mp3_labeler.py

# Automatic mode (no confirmation)
python mp3_labeler.py --auto

# Process specific directory
python mp3_labeler.py -d /path/to/music

# Process single file
python mp3_labeler.py -f song.mp3

# Force reprocess files with existing tags
python mp3_labeler.py --force

# Disable AI features
python mp3_labeler.py --no-ai

# Combine options
python mp3_labeler.py -d ~/Music --auto --force
```

### Test Individual Modules

```bash
# Test AI metadata fetching
python ai_metadata_fetcher.py "Title" "Artist"

# Test filename parser
python filename_parser.py

# Test audio fingerprinting
python audio_fingerprint.py song.mp3

# Test metadata fetcher
python metadata_fetcher.py "Title" "Artist"

# Test lyrics fetcher
python lyrics_fetcher.py "Title" "Artist"

# Test ID3 handler
python id3_handler.py song.mp3
```

---

## 📊 Project Structure

```
mp3-labeler/
├── mp3_labeler.py              # Main program
├── ai_metadata_fetcher.py      # AI metadata module (New!)
├── config_handler.py            # Configuration manager (New!)
├── metadata_fetcher.py          # MusicBrainz API
├── lyrics_fetcher.py            # Lyrics fetching
├── filename_parser.py           # Filename parsing
├── audio_fingerprint.py         # Acoustid fingerprinting
├── id3_handler.py               # ID3 tag read/write
├── human_review.py              # Interactive review
├── config.example.json          # Configuration template
├── requirements.txt             # Dependencies
├── README.md                    # This file
└── README_CN.md                 # Chinese documentation
```

---

## 🔧 Configuration

### AI API Setup

1. **Get Gemini API Key** (Free):
   - Visit: https://aistudio.google.com/app/apikey
   - Create a new project
   - Generate API key
   - Run: `python config_handler.py`
   - Paste your API key

2. **Configuration File** (`config.json`):
   ```json
   {
     "gemini_api_key": "your_api_key_here",
     "gemini_enabled": true,
     "gemini_model": "gemini-2.5-flash"
   }
   ```

**Security Note**: `config.json` is automatically added to `.gitignore` and will NOT be uploaded to GitHub.

---

## 📋 ID3 Tag Mapping

| ID3v2.3 Frame | Description | Example |
|---------------|-------------|---------|
| TIT2 | Title | 把悲伤留给自己 |
| TPE1 | Artist | 陈升 |
| TALB | Album | 私奔 |
| TDRC | Year | 1994 |
| TCON | Genre | Mandopop |
| TRCK | Track Number | 03 |
| COMM | Comment | 电影《xxx》主题曲 |
| USLT | Lyrics | [Unsynchronized lyrics] |
| APIC | Cover Art | [JPEG/PNG image] |

---

## ⚠️ Important Notes

### Privacy & Security
- ✅ `config.json` is excluded from version control
- ✅ API keys are never shared or uploaded
- ✅ All network requests use HTTPS

### API Limitations
- **Gemini API**: 15 requests/minute (free tier)
- **MusicBrainz**: 1 request/second
- **Acoustid**: Rate limited

### Best Practices
1. **Backup your files** before batch processing
2. **Test with a few files** first using interactive mode
3. **Use `--auto` mode** only after verifying results
4. **Check AI statistics** after processing to monitor success rate

---

## ❓ FAQ

### Q: AI returns 503 error?

**A**: This is normal API overload. The tool automatically retries up to 3 times with exponential backoff (2s, 4s, 6s).

### Q: Album cover not found?

**A**: Some albums (especially live performances, variety shows) may not be in MusicBrainz. You can:
- Use MP3tag software to manually add covers
- The tool provides search keywords suggested by AI
- Add covers later after processing

### Q: How to disable AI?

**A**: Use `--no-ai` flag or set `"gemini_enabled": false` in `config.json`.

### Q: AI provides incorrect metadata?

**A**:
- Use interactive mode to edit before writing
- Use `--no-ai` to fallback to traditional methods
- AI improves with better artist/title information

### Q: Can I use offline?

**A**: No. This tool requires internet for:
- AI API requests
- MusicBrainz metadata
- Lyrics fetching
- Cover image downloads

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

### Areas for Contribution
- Add new lyrics sources
- Support for more audio formats (FLAC, M4A, etc.)
- Additional metadata providers
- UI improvements
- Documentation improvements

---

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Google Gemini API** for AI-powered metadata extraction
- **MusicBrainz** for comprehensive music database
- **Acoustid** for audio fingerprinting
- **Mutagen** for ID3 tag handling

---

## 📝 Changelog

### v2.0.0 (2025-01-07)
- ✨ **NEW**: AI-powered metadata retrieval using Gemini API
- ✨ **NEW**: Intelligent artist formatting for collaborations
- ✨ **NEW**: Automatic context detection (movie themes, etc.)
- ✨ **NEW**: Configuration management system
- ✨ **NEW**: Auto-retry mechanism for API failures
- ✨ **NEW**: Multi-strategy album cover search
- 📝 Documentation improvements
- 🐛 Bug fixes and performance improvements

### v1.0.0 (2025-01-05)
- ✅ Initial release
- ✅ Filename parsing
- ✅ Audio fingerprinting
- ✅ MusicBrainz integration
- ✅ Lyrics fetching
- ✅ ID3v2.3 tag writing
- ✅ Human review mode

---

## 📧 Contact

For questions, suggestions, or issues:
- Open an issue on GitHub
- Check the [中文文档](README_CN.md) for Chinese users

---

<div align="center">

**⭐ Star this repo if it helps you!**

Made with ❤️ by [Your Name]

</div>
