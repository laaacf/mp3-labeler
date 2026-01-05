#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
歌词获取模块
从多个来源搜索并获取歌词
支持时间轴歌词（LRC格式）
"""

import requests
from typing import Optional, Dict, List
import re
from urllib.parse import quote


class LyricsFetcher:
    """歌词获取器"""

    def __init__(self):
        """初始化歌词获取器"""
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def fetch_lyrics(self, title: str, artist: str = '') -> Dict[str, any]:
        """
        获取歌词（带时间轴）

        Args:
            title: 歌曲标题
            artist: 歌手名

        Returns:
            {
                'success': 是否成功,
                'lyrics': 歌词内容（LRC格式）,
                'plain_lyrics': 纯文本歌词,
                'source': 歌词来源
            }
        """
        # 尝试多个歌词源
        sources = [
            self._fetch_from_netease,
            self._fetch_from_qqmusic,
            self._fetch_from_generic
        ]

        for fetch_func in sources:
            try:
                result = fetch_func(title, artist)
                if result['success']:
                    return result
            except Exception as e:
                continue

        return {
            'success': False,
            'error': '未能获取到歌词'
        }

    def _fetch_from_netease(self, title: str, artist: str) -> Dict[str, any]:
        """
        从网易云音乐获取歌词
        """
        # 网易云音乐搜索API
        search_url = "https://music.163.com/api/search/get/web"
        params = {
            's': f'{title} {artist}',
            'type': '1',
            'limit': '5'
        }

        try:
            response = requests.get(
                search_url,
                params=params,
                headers=self.headers,
                timeout=10
            )

            data = response.json()

            if data.get('code') == 200 and data.get('result', {}).get('songs'):
                song_id = data['result']['songs'][0]['id']

                # 获取歌词
                lyrics_url = f"https://music.163.com/api/song/lyric?id={song_id}"
                lyrics_response = requests.get(
                    lyrics_url,
                    headers=self.headers,
                    timeout=10
                )

                lyrics_data = lyrics_response.json()

                if lyrics_data.get('code') == 200:
                    lrc = lyrics_data.get('lrc', {}).get('lyric', '')

                    if lrc:
                        return {
                            'success': True,
                            'lyrics': lrc,
                            'plain_lyrics': self._lrc_to_plain(lrc),
                            'source': '网易云音乐'
                        }

            return {'success': False}

        except Exception as e:
            return {'success': False}

    def _fetch_from_qqmusic(self, title: str, artist: str) -> Dict[str, any]:
        """
        从QQ音乐获取歌词
        注意：QQ音乐API需要加密参数，这里提供简化版本
        """
        # QQ音乐的歌词获取比较复杂，需要特殊的加密
        # 这里作为占位符，实际使用时可能需要额外的库
        return {'success': False}

    def _fetch_from_generic(self, title: str, artist: str) -> Dict[str, any]:
        """
        使用通用歌词搜索引擎
        这里可以实现其他歌词源的搜索逻辑
        """
        # 可以集成其他歌词API，如：
        # - Genius API
        # - Musixmatch API
        # - Lyrics.ovh
        return {'success': False}

    def _lrc_to_plain(self, lrc: str) -> str:
        """
        将LRC格式歌词转换为纯文本

        Args:
            lrc: LRC格式歌词

        Returns:
            纯文本歌词
        """
        # 移除时间标签 [mm:ss.xx]
        plain = re.sub(r'\[\d+:\d+\.\d+\]', '', lrc)
        # 移除其他标签
        plain = re.sub(r'\[.*?\]', '', plain)
        # 清理空行
        lines = [line.strip() for line in plain.split('\n') if line.strip()]
        return '\n'.join(lines)

    def save_lrc_file(self, lrc_content: str, mp3_file: str) -> str:
        """
        保存LRC歌词文件

        Args:
            lrc_content: LRC格式歌词内容
            mp3_file: MP3文件路径

        Returns:
            LRC文件路径
        """
        lrc_file = mp3_file.replace('.mp3', '.lrc')

        with open(lrc_file, 'w', encoding='utf-8') as f:
            f.write(lrc_content)

        return lrc_file


# 测试代码
if __name__ == '__main__':
    import sys

    fetcher = LyricsFetcher()

    if len(sys.argv) >= 2:
        title = sys.argv[1]
        artist = sys.argv[2] if len(sys.argv) >= 3 else ''

        print(f"获取歌词: {title} - {artist or '未知歌手'}\n")
        result = fetcher.fetch_lyrics(title, artist)

        if result['success']:
            print("✓ 获取成功！")
            print(f"来源: {result['source']}\n")
            print("歌词预览（前200字）：")
            print(result['plain_lyrics'][:200] + "...")
        else:
            print(f"✗ 获取失败: {result.get('error', '未知错误')}")
    else:
        print("用法: python lyrics_fetcher.py <歌名> [歌手]")
