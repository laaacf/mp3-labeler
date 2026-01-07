#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 音乐元数据获取模块
使用 Google Gemini API 获取完整的音乐信息
包括：专辑、歌手、风格、发行年份、歌词、封面图搜索关键词等
"""

import os
import json
import re
from typing import Optional, Dict
import requests
from config_handler import ConfigHandler


class AIMetadataFetcher:
    """AI 音乐元数据获取器"""

    def __init__(self, api_key: Optional[str] = None, auto_setup: bool = True):
        """
        初始化 AI 元数据获取器

        Args:
            api_key: Gemini API Key（可选，如果不提供则从配置文件读取）
            auto_setup: 是否自动引导用户配置 API Key（默认 True）
        """
        self.config_handler = ConfigHandler()

        # 优先级：传入的 API Key > 配置文件 > 环境变量
        self.api_key = api_key or self.config_handler.get_api_key('gemini') or os.getenv('GEMINI_API_KEY')

        # 如果没有 API Key 且启用自动配置，引导用户设置
        if not self.api_key and auto_setup:
            self.api_key = self.config_handler.setup_gemini_api_key()

        if not self.api_key:
            print("⚠️  警告: 未配置 Gemini API Key")
            print("   AI 元数据获取功能将不可用")
            print("   请运行: python config_handler.py 进行配置")
            print("   或访问: https://aistudio.google.com/app/apikey")

        # Gemini API 端点（使用 gemini-2.5-flash，快速且免费）
        self.api_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

        # HTTP 请求头
        self.headers = {
            'Content-Type': 'application/json'
        }

    def fetch_metadata(self, title: str, artist: Optional[str] = None, max_retries: int = 3) -> Dict[str, any]:
        """
        使用 AI 获取音乐元数据（支持自动重试）

        Args:
            title: 歌曲标题
            artist: 歌手名（可选）
            max_retries: 最大重试次数（默认 3 次）

        Returns:
            元数据字典：
            {
                'success': 是否成功,
                'title': 歌曲标题,
                'artist': 歌手名（已格式化）,
                'album': 专辑名,
                'year': 发行年份,
                'genre': 音乐风格,
                'track_number': 音轨号,
                'lyrics': 歌词,
                'comment': 补充说明（如：电影《xxx》主题曲）,
                'cover_search_keywords': 封面搜索关键词,
                'raw_response': AI 原始响应
            }
        """
        if not self.api_key:
            return {
                'success': False,
                'error': '未配置 Gemini API Key'
            }

        # 自动重试机制
        for attempt in range(1, max_retries + 1):
            try:
                # 构建 prompt
                prompt = self._build_prompt(title, artist)

                # 调用 Gemini API
                response = self._call_gemini_api(prompt)

                if not response.get('success'):
                    # 检查是否是 503 错误（服务过载）
                    if '503' in str(response.get('error', '')) or 'overloaded' in str(response.get('error', '')).lower():
                        if attempt < max_retries:
                            import time
                            wait_time = attempt * 2  # 递增等待时间：2秒、4秒、6秒
                            print(f"  ⏳ API 过载，{wait_time} 秒后重试 ({attempt}/{max_retries})...")
                            time.sleep(wait_time)
                            continue

                    return response

                # 解析 AI 返回的结构化数据
                parsed_data = self._parse_ai_response(response['text'])

                if not parsed_data.get('success'):
                    return parsed_data

                # 返回解析后的数据
                return {
                    'success': True,
                    **parsed_data,
                    'raw_response': response['text']
                }

            except Exception as e:
                if attempt < max_retries:
                    import time
                    wait_time = attempt * 2
                    print(f"  ⏳ 查询失败，{wait_time} 秒后重试 ({attempt}/{max_retries})...")
                    time.sleep(wait_time)
                    continue

                return {
                    'success': False,
                    'error': f'AI 元数据获取失败: {str(e)}'
                }

        # 所有重试都失败
        return {
            'success': False,
            'error': f'AI 查询失败，已重试 {max_retries} 次'
        }

    def _build_prompt(self, title: str, artist: Optional[str]) -> str:
        """
        构建 AI 查询 prompt

        Args:
            title: 歌曲标题
            artist: 歌手名

        Returns:
            prompt 字符串
        """
        # 构建查询描述
        if artist:
            query_desc = f"歌曲《{title}》，歌手：{artist}"
        else:
            query_desc = f"歌曲《{title}》"

        prompt = f"""你是一个专业的音乐库管理助手。请帮我查找以下歌曲的完整 ID3 元数据信息：

**查询内容：** {query_desc}

**请提供以下信息，并以 JSON 格式返回：**

```json
{{
  "title": "歌曲标题",
  "artist": "歌手名（注意：如果是合唱，使用半角逗号+空格分隔，例如：张靓颖, 韩庚）",
  "album": "专辑名称（优先提供官方发行的专辑名称，而不是现场版本或合辑）",
  "year": "发行年份（4位数字）",
  "genre": "音乐风格（如：Pop, Rock, Mandopop 等）",
  "track_number": "音轨号（如：03, 07 等）",
  "lyrics": "完整歌词（纯文本格式）",
  "comment": "补充说明（如：电影《xxx》主题曲、电视剧片尾曲、翻唱版本等信息）",
  "cover_search_keywords": "用于搜索封面图的关键词（建议格式：歌手名+专辑名+封面，例如：陈升 私奔 专辑封面）",
  "notes": "其他需要注意的信息（如：这首歌是翻唱版本、原唱信息等）"
}}
```

**重要提示：**
1. **专辑选择**：如果这首歌有多个版本（原版、现场版、影视版等），请优先提供**首次正式发行的专辑**，因为这样更容易找到封面图
2. **歌手格式**：如果是合唱，必须使用 `歌手1, 歌手2` 格式（半角逗号+空格）
3. **补充说明**：如果这首歌是电影/电视剧主题曲，或有特殊版本信息，请务必在 comment 字段中说明
4. **封面搜索关键词**：请提供最有效的搜索词，帮助用户找到正确的封面图
5. **准确性**：请确保提供的信息准确，如果不确定某个字段，可以留空或填写 "未知"

请直接返回 JSON 格式，不要添加其他解释文字。"""

        return prompt

    def _call_gemini_api(self, prompt: str) -> Dict[str, any]:
        """
        调用 Gemini API

        Args:
            prompt: 提示词

        Returns:
            {
                'success': 是否成功,
                'text': 返回的文本,
                'error': 错误信息
            }
        """
        try:
            # 构建请求数据
            data = {
                "contents": [{
                    "parts": [{
                        "text": prompt
                    }]
                }]
            }

            # 添加 API Key 到 URL
            url = f"{self.api_url}?key={self.api_key}"

            # 发送请求
            response = requests.post(
                url,
                headers=self.headers,
                json=data,
                timeout=30
            )

            # 检查响应状态
            if response.status_code != 200:
                return {
                    'success': False,
                    'error': f'API 请求失败 (HTTP {response.status_code}): {response.text}'
                }

            # 解析响应
            result = response.json()

            # 提取生成的文本
            if 'candidates' in result and len(result['candidates']) > 0:
                text = result['candidates'][0]['content']['parts'][0]['text']
                return {
                    'success': True,
                    'text': text.strip()
                }
            else:
                return {
                    'success': False,
                    'error': 'API 返回格式异常'
                }

        except Exception as e:
            return {
                'success': False,
                'error': f'API 调用异常: {str(e)}'
            }

    def _parse_ai_response(self, text: str) -> Dict[str, any]:
        """
        解析 AI 返回的 JSON 格式数据

        Args:
            text: AI 返回的文本

        Returns:
            解析后的元数据
        """
        try:
            # 尝试提取 JSON 代码块
            # AI 可能返回 ```json ... ``` 或直接返回 JSON
            json_match = re.search(r'```json\s*(.*?)\s*```', text, re.DOTALL)

            if json_match:
                json_str = json_match.group(1)
            else:
                # 如果没有代码块标记，尝试直接解析整个文本
                json_match = re.search(r'\{.*\}', text, re.DOTALL)
                if json_match:
                    json_str = json_match.group(0)
                else:
                    return {
                        'success': False,
                        'error': '无法从 AI 响应中提取 JSON 数据'
                    }

            # 解析 JSON
            data = json.loads(json_str)

            # 验证必需字段
            required_fields = ['title', 'artist']
            missing_fields = [f for f in required_fields if not data.get(f)]

            if missing_fields:
                return {
                    'success': False,
                    'error': f'AI 返回数据缺少必需字段: {", ".join(missing_fields)}'
                }

            # 返回解析后的数据
            return {
                'success': True,
                'title': data.get('title', ''),
                'artist': data.get('artist', ''),
                'album': data.get('album', ''),
                'year': data.get('year', ''),
                'genre': data.get('genre', ''),
                'track_number': data.get('track_number', ''),
                'lyrics': data.get('lyrics', ''),
                'comment': data.get('comment', ''),
                'cover_search_keywords': data.get('cover_search_keywords', ''),
                'notes': data.get('notes', '')
            }

        except json.JSONDecodeError as e:
            return {
                'success': False,
                'error': f'JSON 解析失败: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'数据解析异常: {str(e)}'
            }


# 测试代码
if __name__ == '__main__':
    import sys

    # 检查 API Key
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("❌ 请先设置环境变量 GEMINI_API_KEY")
        print("   获取 API Key: https://aistudio.google.com/app/apikey")
        sys.exit(1)

    fetcher = AIMetadataFetcher(api_key=api_key)

    if len(sys.argv) >= 2:
        title = sys.argv[1]
        artist = sys.argv[2] if len(sys.argv) >= 3 else None

        print(f"AI 查询: {title} - {artist or '未知歌手'}\n")
        print("正在调用 Gemini API...")
        result = fetcher.fetch_metadata(title, artist)

        if result['success']:
            print("✓ AI 查询成功！\n")
            print("=" * 60)
            print(f"歌名: {result['title']}")
            print(f"歌手: {result['artist']}")
            print(f"专辑: {result['album']}")
            print(f"年份: {result['year']}")
            print(f"风格: {result['genre']}")
            print(f"音轨: {result['track_number']}")
            print(f"备注: {result['comment']}")
            print(f"封面搜索关键词: {result['cover_search_keywords']}")
            if result.get('notes'):
                print(f"其他说明: {result['notes']}")
            print("=" * 60)

            if result.get('lyrics'):
                print("\n歌词预览（前200字）：")
                print(result['lyrics'][:200] + "...")
        else:
            print(f"✗ AI 查询失败: {result['error']}")
    else:
        print("用法: python ai_metadata_fetcher.py <歌名> [歌手]")
        print("\n示例:")
        print("  python ai_metadata_fetcher.py 把悲伤留给自己 陈升")
        print("  python ai_metadata_fetcher.py 有多少爱可以重来 张靓颖, 韩庚")
