#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
音乐元数据获取模块
使用MusicBrainz API获取完整的音乐信息
包括：专辑、歌手、风格、发行年份等
"""

import musicbrainzngs
from typing import Optional, Dict, List
import time
import requests
from io import BytesIO


class MetadataFetcher:
    """音乐元数据获取器"""

    def __init__(self):
        """
        初始化元数据获取器
        """
        # 设置MusicBrainz应用信息
        musicbrainzngs.set_useragent(
            "mp3-labeler",
            "1.0",
            "https://github.com/yourusername/mp3-labeler"
        )

        # HTTP请求头
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def search_metadata(self, title: str, artist: Optional[str] = None) -> Dict[str, any]:
        """
        搜索并获取音乐元数据

        Args:
            title: 歌曲标题
            artist: 歌手名（可选）

        Returns:
            元数据字典：
            {
                'success': 是否成功,
                'title': 歌曲标题,
                'artist': 歌手名,
                'album': 专辑名,
                'year': 发行年份,
                'genre': 音乐风格,
                'track_number': 音轨号,
                'cover_url': 封面图片URL,
                'candidates': 候选列表
            }
        """
        try:
            # 构建搜索查询
            query = f'recording:"{title}"'
            if artist:
                query += f' AND artist:"{artist}"'

            # 搜索录音
            result = musicbrainzngs.search_recordings(
                query=query,
                limit=10
            )

            if not result.get('recording-list'):
                return {
                    'success': False,
                    'error': '未找到匹配的录音'
                }

            # 解析搜索结果
            candidates = []
            for recording in result['recording-list']:
                metadata = self._parse_recording(recording)
                candidates.append(metadata)

            # 选择最佳匹配：优先选择最早发行的原版
            best_match = self._select_best_match(candidates)

            return {
                'success': True,
                **best_match,
                'candidates': candidates
            }

        except Exception as e:
            return {
                'success': False,
                'error': f'元数据获取失败: {str(e)}'
            }

    def _select_best_match(self, candidates: List[Dict]) -> Dict:
        """
        从候选列表中选择最佳匹配
        优先级：
        1. 知名歌手优先（避免选择翻唱版本）
        2. 最早发行年份
        3. 第一个候选

        Args:
            candidates: 候选列表

        Returns:
            最佳候选
        """
        if not candidates:
            return {}

        # 常见知名歌手列表（可以从文件配置）
        # 这里列出一些华语乐坛的知名歌手
        famous_artists = [
            '张学友', '張學友', 'Jacky Cheung',
            '刘德华', '劉德華', 'Andy Lau',
            '陈奕迅', '陳奕迅', 'Eason Chan',
            '王菲', 'Faye Wong',
            '邓丽君', '鄧麗君', 'Teresa Teng',
            '周杰伦', 'Jay Chou',
            '李宗盛', 'Jonathan Lee',
            '罗大佑', 'Lo Ta-yu'
        ]

        # 优先选择知名歌手
        for candidate in candidates:
            artist = candidate.get('artist', '')
            if any(famous in artist for famous in famous_artists):
                return candidate

        # 如果没有知名歌手，过滤出有年份的候选
        with_year = [c for c in candidates if c.get('year')]

        if with_year:
            # 按年份排序，选择最早的
            sorted_by_year = sorted(with_year, key=lambda x: x.get('year', '9999'))
            return sorted_by_year[0]
        else:
            # 如果都没有年份信息，返回第一个
            return candidates[0]

    def _parse_recording(self, recording: Dict) -> Dict[str, any]:
        """
        解析MusicBrainz录音信息

        Args:
            recording: MusicBrainz录音数据

        Returns:
            解析后的元数据
        """
        metadata = {
            'title': recording.get('title', ''),
            'artist': '',
            'album': '',
            'year': '',
            'genre': '',
            'track_number': '',
            'cover_url': ''
        }

        # 提取歌手信息
        if 'artist-credit' in recording:
            artists = []
            for credit in recording['artist-credit']:
                if 'artist' in credit:
                    artists.append(credit['artist'].get('name', ''))
            metadata['artist'] = ', '.join(artists)

        # 提取专辑信息（选择最早的发行版本）
        if 'release-list' in recording:
            releases = recording['release-list']

            # 按发行日期排序，选择最早的
            sorted_releases = sorted(
                releases,
                key=lambda r: r.get('date', '9999')
            )

            if sorted_releases:
                earliest_release = sorted_releases[0]
                metadata['album'] = earliest_release.get('title', '')
                metadata['year'] = earliest_release.get('date', '')[:4]  # 只取年份

                # 提取音轨号
                if 'medium-list' in earliest_release:
                    for medium in earliest_release['medium-list']:
                        if 'track-list' in medium:
                            for track in medium['track-list']:
                                if track.get('recording', {}).get('id') == recording.get('id'):
                                    metadata['track_number'] = track.get('number', '')
                                    break

        # 提取封面图片URL
        # 注意：MusicBrainz本身不提供封面，需要使用Cover Art Archive
        if 'release-list' in recording and recording['release-list']:
            release_id = recording['release-list'][0].get('id')
            if release_id:
                metadata['cover_url'] = f"https://coverartarchive.org/release/{release_id}/front"

        return metadata

    def get_release_details(self, release_id: str) -> Dict[str, any]:
        """
        获取发行版本的详细信息

        Args:
            release_id: MusicBrainz发行ID

        Returns:
            发行详情字典
        """
        try:
            # 添加延迟以避免API速率限制
            time.sleep(1)

            release = musicbrainzngs.get_release_by_id(
                release_id,
                includes=['artist-credits', 'recordings', 'release-groups']
            )

            return {
                'success': True,
                'data': release
            }

        except Exception as e:
            return {
                'success': False,
                'error': f'获取发行详情失败: {str(e)}'
            }

    def download_cover_image(self, cover_url: str) -> Optional[bytes]:
        """
        下载封面图片

        Args:
            cover_url: 封面图片URL

        Returns:
            图片二进制数据，失败返回None
        """
        if not cover_url:
            return None

        try:
            response = requests.get(
                cover_url,
                headers=self.headers,
                timeout=15
            )

            if response.status_code == 200:
                # 检查是否是有效的图片
                content_type = response.headers.get('Content-Type', '')

                if content_type.startswith('image/'):
                    return response.content
                else:
                    return None

            return None

        except Exception as e:
            print(f'  ⚠️  下载封面失败: {str(e)}')
            return None

    def get_image_mime_type(self, image_data: bytes) -> str:
        """
        根据图片数据判断MIME类型

        Args:
            image_data: 图片二进制数据

        Returns:
            MIME类型（image/jpeg, image/png等）
        """
        # 检查图片文件头
        if image_data.startswith(b'\xFF\xD8\xFF'):
            return 'image/jpeg'
        elif image_data.startswith(b'\x89\x50\x4E\x47'):
            return 'image/png'
        elif image_data.startswith(b'GIF89a') or image_data.startswith(b'GIF87a'):
            return 'image/gif'
        elif image_data.startswith(b'BM'):
            return 'image/bmp'
        else:
            # 默认返回JPEG
            return 'image/jpeg'

    def search_artist_image(self, artist_name: str) -> Optional[bytes]:
        """
        搜索艺人图片作为备用封面

        使用MusicBrainz API搜索艺人信息，获取艺人图片

        Args:
            artist_name: 艺人名称

        Returns:
            图片二进制数据，失败返回None
        """
        if not artist_name:
            return None

        # 如果有多个歌手（用顿号、逗号、&等分隔），只取第一个歌手
        # 分隔符：、（中文顿号），（逗号），&（and符号），/（斜杠）
        separators = ['、', ',', '，', '&', '/', ' feat. ', 'Feat.', ' FEAT ', 'feat ', ' with ']
        primary_artist = artist_name

        for sep in separators:
            if sep in artist_name:
                primary_artist = artist_name.split(sep)[0].strip()
                break

        # 如果提取的第一个歌手为空，使用原字符串
        if not primary_artist:
            primary_artist = artist_name

        # 如果有多个歌手，显示正在使用第一个歌手搜索
        if primary_artist != artist_name:
            print(f"  ℹ️  使用第一歌手 '{primary_artist}' 搜索图片")

        try:
            # 搜索艺人（使用第一个歌手）
            import time
            time.sleep(1)  # 避免API速率限制

            result = musicbrainzngs.search_artists(
                query=primary_artist,
                limit=1
            )

            if not result.get('artist-list'):
                return None

            artist = result['artist-list'][0]
            artist_id = artist.get('id')

            if not artist_id:
                return None

            # 尝试从Cover Art Archive获取艺人图片
            # 注意：Cover Art Archive主要提供专辑封面，艺人图片较少
            # 这里使用一个简单的方法：搜索该艺人的最热门专辑的封面
            time.sleep(1)

            artist_releases = musicbrainzngs.browse_releases(
                artist_id,
                release_type=['album'],
                limit=10
            )

            if artist_releases.get('release-list'):
                # 选择第一个发布的专辑
                releases = sorted(
                    artist_releases['release-list'],
                    key=lambda r: r.get('date', '9999')
                )

                if releases:
                    release_id = releases[0].get('id')
                    cover_url = f"https://coverartarchive.org/release/{release_id}/front"

                    # 下载封面
                    cover_data = self.download_cover_image(cover_url)
                    if cover_data:
                        print(f"  ✓ 使用专辑封面作为艺人图片")
                        return cover_data

            return None

        except Exception as e:
            # 静默失败，不打印错误
            return None


# 测试代码
if __name__ == '__main__':
    import sys

    fetcher = MetadataFetcher()

    if len(sys.argv) >= 2:
        title = sys.argv[1]
        artist = sys.argv[2] if len(sys.argv) >= 3 else None

        print(f"搜索: {title} - {artist or '未知歌手'}\n")
        result = fetcher.search_metadata(title, artist)

        if result['success']:
            print("✓ 获取成功！")
            print(f"歌名: {result['title']}")
            print(f"歌手: {result['artist']}")
            print(f"专辑: {result['album']}")
            print(f"年份: {result['year']}")
            print(f"音轨: {result['track_number']}")
        else:
            print(f"✗ 获取失败: {result['error']}")
    else:
        print("用法: python metadata_fetcher.py <歌名> [歌手]")
