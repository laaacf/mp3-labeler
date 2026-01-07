#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MP3音乐标签规范化工具 - 主程序
整合所有模块，提供批量处理功能
"""

import os
import sys
from pathlib import Path
from typing import Dict, Optional, List
from tqdm import tqdm

# 导入自定义模块
from filename_parser import FilenameParser
from audio_fingerprint import AudioFingerprinter
from metadata_fetcher import MetadataFetcher
from ai_metadata_fetcher import AIMetadataFetcher
from lyrics_fetcher import LyricsFetcher
from id3_handler import ID3Handler
from human_review import HumanReviewer


class MP3Labeler:
    """MP3标签规范化处理器"""

    def __init__(self, auto_mode: bool = False, force_mode: bool = False, enable_ai: bool = True):
        """
        初始化MP3标签处理器

        Args:
            auto_mode: 自动模式（跳过人工审核）
            force_mode: 强制模式（重新处理已有标签的文件）
            enable_ai: 是否启用 AI 元数据获取（默认 True）
        """
        self.auto_mode = auto_mode
        self.force_mode = force_mode
        self.enable_ai = enable_ai

        # 初始化各个模块
        self.parser = FilenameParser()
        self.fingerprinter = AudioFingerprinter()
        self.metadata_fetcher = MetadataFetcher()

        # AI 元数据获取器（如果启用）
        if self.enable_ai:
            self.ai_metadata_fetcher = AIMetadataFetcher(auto_setup=False)  # 不自动设置，稍后按需设置
        else:
            self.ai_metadata_fetcher = None

        self.lyrics_fetcher = LyricsFetcher()
        self.id3_handler = ID3Handler()
        self.reviewer = HumanReviewer()

        # 统计信息
        self.stats = {
            'total': 0,
            'success': 0,
            'failed': 0,
            'skipped': 0,
            'ai_used': 0,  # AI 查询次数
            'ai_success': 0  # AI 成功次数
        }

    def process_directory(self, directory: str):
        """
        批量处理目录下的所有MP3文件

        Args:
            directory: 目录路径
        """
        # 查找所有MP3文件（包括大写扩展名.MP3）
        mp3_files = list(Path(directory).glob('**/*.mp3')) + list(Path(directory).glob('**/*.MP3'))

        if not mp3_files:
            print(f"❌ 在 {directory} 中未找到MP3文件")
            return

        print(f"\n找到 {len(mp3_files)} 个MP3文件")
        print(f"{'='*60}\n")

        self.stats['total'] = len(mp3_files)

        # 处理每个文件
        for mp3_file in tqdm(mp3_files, desc="处理进度"):
            self.process_file(str(mp3_file))
            print()  # 空行分隔

        # 显示统计信息
        self._show_stats()

    def process_file(self, mp3_file: str) -> bool:
        """
        处理单个MP3文件

        Args:
            mp3_file: MP3文件路径

        Returns:
            是否成功处理
        """
        filename = os.path.basename(mp3_file)

        print(f"{'─'*60}")
        print(f"处理: {filename}")
        print(f"{'─'*60}")

        # 检查文件是否已有有效标签（强制模式下跳过检查）
        if self.id3_handler.has_valid_tags(mp3_file):
            if self.force_mode:
                print("ℹ️  文件已有ID3标签，强制模式将重新处理")
            else:
                print("✓ 文件已有有效的ID3标签，跳过处理")
                self.stats['skipped'] += 1
                return True

        # 步骤0: 读取现有ID3标签并与文件名比对
        print("\n[0/7] 读取现有ID3标签...")
        existing_tags = self.id3_handler.read_tags(mp3_file)

        print(f"  现有标签 - 歌名: {existing_tags.get('title') or '(空)'}")
        print(f"  现有标签 - 歌手: {existing_tags.get('artist') or '(空)'}")

        # 步骤1: 从文件名提取信息
        print("\n[1/7] 从文件名提取信息...")
        parsed_info = self.parser.parse_filename(filename)

        print(f"  文件名解析 - 歌名: {parsed_info['title']}")
        print(f"  文件名解析 - 歌手: {parsed_info['artist'] or '未识别'}")
        print(f"  置信度: {parsed_info['confidence']}")

        # 比对ID3标签和文件名解析结果
        title, artist = self._merge_tag_info(existing_tags, parsed_info)

        if existing_tags.get('title') and title == existing_tags.get('title'):
            print(f"\n  ✓ 确认歌名: {title}（与ID3标签一致）")
        elif existing_tags.get('title') and title != existing_tags.get('title'):
            print(f"\n  ℹ️  使用文件名解析结果: {title}（ID3标签为: {existing_tags.get('title')}）")

        # 显示最终使用的歌名和歌手
        print(f"\n  ✓ 最终歌名: {title}")
        print(f"  ✓ 最终歌手: {artist or '未识别'}")

        if parsed_info['confidence'] == 'low':
            print("\n[2/7] 文件名识别置信度低，尝试音频指纹识别...")
            fingerprint_result = self.fingerprinter.identify_song(mp3_file)

            if fingerprint_result['success']:
                print(f"  ✓ 识别成功: {fingerprint_result['title']} - {fingerprint_result['artist']}")
                print(f"  匹配度: {fingerprint_result['score']:.2f}")

                # 如果指纹识别置信度高，使用识别结果
                if fingerprint_result['confidence'] == 'high':
                    title = fingerprint_result['title']
                    artist = fingerprint_result['artist']
                else:
                    # 置信度不高，显示候选让用户选择
                    if not self.auto_mode:
                        selected = self.reviewer.review_candidates(
                            filename,
                            fingerprint_result['candidates']
                        )
                        if selected:
                            title = selected['title']
                            artist = selected['artist']
                        else:
                            print("  ✗ 用户跳过此文件")
                            self.stats['skipped'] += 1
                            return False
            else:
                print(f"  ✗ 音频指纹识别失败: {fingerprint_result.get('error', '未知错误')}")

                # 如果仍然无法确定，询问用户
                if not self.auto_mode and parsed_info['confidence'] == 'low':
                    print("\n无法自动识别，需要人工确认")
                    manual_info = self.reviewer._manual_input()
                    if manual_info:
                        title = manual_info['title']
                        artist = manual_info['artist']
                    else:
                        print("  ✗ 用户跳过此文件")
                        self.stats['skipped'] += 1
                        return False

        # 步骤3: 获取完整元数据（优先使用 AI）
        print(f"\n[3/7] 获取完整元数据...")

        # 初始化元数据和封面相关变量
        metadata = {
            'title': title,
            'artist': artist,
            'album': None,
            'year': None,
            'genre': None,
            'track_number': None,
            'comment': None  # AI 提供的补充说明
        }
        cover_data = None
        cover_mime = None
        lyrics = None

        # 策略 1: 尝试使用 AI 获取元数据
        if self.ai_metadata_fetcher and self.ai_metadata_fetcher.api_key:
            print(f"  🤖 尝试使用 AI 获取元数据...")
            self.stats['ai_used'] += 1

            ai_result = self.ai_metadata_fetcher.fetch_metadata(title, artist)

            if ai_result['success']:
                print(f"  ✓ AI 查询成功！")
                print(f"     专辑: {ai_result['album'] or '未知'}")
                print(f"     年份: {ai_result['year'] or '未知'}")
                print(f"     风格: {ai_result['genre'] or '未知'}")
                print(f"     音轨: {ai_result['track_number'] or '未知'}")

                if ai_result.get('comment'):
                    print(f"     备注: {ai_result['comment']}")

                # 使用 AI 提供的信息
                metadata = {
                    'title': ai_result.get('title') or title,
                    'artist': ai_result.get('artist') or artist,
                    'album': ai_result.get('album'),
                    'year': ai_result.get('year'),
                    'genre': ai_result.get('genre'),
                    'track_number': ai_result.get('track_number'),
                    'comment': ai_result.get('comment')
                }

                # AI 提供的歌词
                if ai_result.get('lyrics'):
                    lyrics = ai_result['lyrics']
                    print(f"     ✓ AI 已提供歌词")

                self.stats['ai_success'] += 1

                # 步骤 4: 使用 AI 提供的信息搜索封面
                print(f"\n[4/7] 下载专辑封面...")
                cover_data = self.metadata_fetcher.search_cover_by_ai_metadata(
                    metadata['artist'],
                    metadata['album'],
                    metadata['title']
                )

                if cover_data:
                    cover_mime = self.metadata_fetcher.get_image_mime_type(cover_data)
                    print(f"  ✓ 封面下载成功（格式: {cover_mime}）")

                # 跳过传统元数据获取和歌词获取步骤
                goto_write_tags = True

            else:
                print(f"  ⚠️  AI 查询失败: {ai_result.get('error', '未知错误')}")
                print(f"  📌 回退到传统方式...")
                goto_write_tags = False
        else:
            print(f"  📌 AI 未启用或未配置，使用传统方式...")
            if self.ai_metadata_fetcher and not self.ai_metadata_fetcher.api_key:
                print(f"  💡 提示: 运行 'python config_handler.py' 配置 AI")
            goto_write_tags = False

        # 策略 2: 如果 AI 失败或未启用，使用传统方式
        if not goto_write_tags:
            # 使用 MusicBrainz 获取元数据
            traditional_metadata = self.metadata_fetcher.search_metadata(title, artist)

            if traditional_metadata['success']:
                print(f"  ✓ 元数据获取成功")
                print(f"     专辑: {traditional_metadata['album'] or '未知'}")
                print(f"     年份: {traditional_metadata['year'] or '未知'}")
                print(f"     风格: {traditional_metadata['genre'] or '未知'}")
                print(f"     音轨: {traditional_metadata['track_number'] or '未知'}")

                # 更新元数据
                metadata.update({
                    'album': traditional_metadata.get('album'),
                    'year': traditional_metadata.get('year'),
                    'genre': traditional_metadata.get('genre'),
                    'track_number': traditional_metadata.get('track_number')
                })
            else:
                print(f"  ⚠️  元数据获取失败: {traditional_metadata.get('error', '未知错误')}")

            # 步骤 4: 获取歌词（传统方式）
            print(f"\n[4/7] 获取歌词...")
            lyrics_result = self.lyrics_fetcher.fetch_lyrics(title, artist or '')

            if lyrics_result['success']:
                print(f"  ✓ 歌词获取成功（来源: {lyrics_result['source']}）")
                lyrics = lyrics_result['plain_lyrics']
            else:
                print(f"  ⚠️  歌词获取失败")

            # 步骤 5: 下载封面图片（传统方式）
            print(f"\n[5/7] 下载专辑封面...")

            if traditional_metadata.get('cover_url'):
                cover_data = self.metadata_fetcher.download_cover_image(traditional_metadata['cover_url'])

                if cover_data:
                    cover_mime = self.metadata_fetcher.get_image_mime_type(cover_data)
                    print(f"  ✓ 封面下载成功（格式: {cover_mime}）")
                else:
                    print(f"  ⚠️  封面下载失败，尝试获取歌手图片...")
                    # 尝试获取歌手图片作为备用
                    final_artist = traditional_metadata.get('artist') or artist
                    if final_artist:
                        cover_data = self.metadata_fetcher.search_artist_image(final_artist)
                        if cover_data:
                            cover_mime = self.metadata_fetcher.get_image_mime_type(cover_data)
                            print(f"  ✓ 歌手图片下载成功（格式: {cover_mime}）")
            else:
                print(f"  ⚠️  未找到封面URL，尝试获取歌手图片...")
                # 尝试获取歌手图片作为备用
                final_artist = traditional_metadata.get('artist') or artist
                if final_artist:
                    cover_data = self.metadata_fetcher.search_artist_image(final_artist)
                    if cover_data:
                        cover_mime = self.metadata_fetcher.get_image_mime_type(cover_data)
                        print(f"  ✓ 歌手图片下载成功（格式: {cover_mime}）")

        # 步骤6: 让用户确认并写入标签
        print(f"\n[6/6] 准备写入ID3标签...")

        # 提取原始文件名中的括号内容（电影、电视剧、版本信息等）
        # 这些内容将写入 COMM (备注) 字段
        original_name = filename.replace('.mp3', '').replace('.MP3', '')
        _, bracket_info = self._extract_bracket_info(original_name)

        # 组装元数据
        # 注意：专辑信息来自 metadata,不与括号内容混合
        # 备注字段优先使用 AI 提供的信息，如果没有则使用括号内容
        comment = metadata.get('comment') or bracket_info

        final_metadata = {
            'title': metadata.get('title') or title,
            'artist': metadata.get('artist') or artist,
            'album': metadata.get('album'),
            'year': metadata.get('year'),
            'genre': metadata.get('genre'),
            'track': metadata.get('track_number'),
            'lyrics': lyrics,
            'comment': comment
        }

        # 如果有备注信息,显示提示
        if comment:
            print(f"  ℹ️  备注信息: {comment}")

        if not self.auto_mode:
            # 人工确认
            confirmed = self.reviewer.confirm_metadata(final_metadata)
            if not confirmed:
                print("  ✗ 用户跳过此文件")
                self.stats['skipped'] += 1
                return False

            final_metadata = confirmed

        # 写入ID3标签
        try:
            self.id3_handler.write_tags(
                mp3_file,
                final_metadata,
                cover_data=cover_data,
                cover_mime=cover_mime
            )
            print(f"\n✓ ID3标签写入成功！")

            self.stats['success'] += 1
            return True

        except Exception as e:
            print(f"\n✗ ID3标签写入失败: {str(e)}")
            self.stats['failed'] += 1
            return False

    def _merge_tag_info(self, existing_tags: Dict, parsed_info: Dict) -> tuple:
        """
        合并ID3标签和文件名解析信息

        优先级策略：
        1. 如果ID3标签中的歌名与文件名解析的歌名高度相似，优先使用ID3信息
        2. 否则使用文件名解析结果

        Args:
            existing_tags: 现有ID3标签
            parsed_info: 文件名解析结果

        Returns:
            (title, artist) 元组
        """
        id3_title = existing_tags.get('title', '')
        id3_artist = existing_tags.get('artist', '')
        parsed_title = parsed_info.get('title', '')
        parsed_artist = parsed_info.get('artist')

        # 如果ID3中没有歌名，直接使用文件名解析结果
        if not id3_title:
            return parsed_title, parsed_artist

        # 计算歌名相似度
        similarity = self._calculate_similarity(id3_title, parsed_title)

        # 如果相似度>=80%，认为是一致的，优先使用ID3信息
        if similarity >= 0.8:
            # 使用ID3的歌名，歌手则优先选择非空的那个
            artist = id3_artist or parsed_artist
            return id3_title, artist

        # 相似度低，使用文件名解析结果
        return parsed_title, parsed_artist

    def _calculate_similarity(self, str1: str, str2: str) -> float:
        """
        计算两个字符串的相似度

        使用简单的方法：
        1. 包含关系
        2. 编辑距离（简化版）

        Args:
            str1: 字符串1
            str2: 字符串2

        Returns:
            相似度 (0-1之间)
        """
        if not str1 or not str2:
            return 0.0

        # 标准化：去除空格、括号等
        def normalize(s):
            import re
            # 去除括号内容
            s = re.sub(r'[（(].*?[）)]', '', s)
            # 去除空格和特殊字符
            s = s.replace(' ', '').replace('-', '').replace('_', '')
            return s.lower()

        norm1 = normalize(str1)
        norm2 = normalize(str2)

        # 完全匹配
        if norm1 == norm2:
            return 1.0

        # 包含关系
        if norm1 in norm2 or norm2 in norm1:
            return 0.9

        # 计算编辑距离的简化版本
        # 如果长度差异太大，相似度低
        len1, len2 = len(norm1), len(norm2)
        max_len = max(len1, len2)

        if max_len == 0:
            return 0.0

        # 简单的字符匹配率
        matches = sum(1 for c in norm1 if c in norm2)
        similarity = matches / max_len

        return similarity

    def _extract_bracket_info(self, title: str) -> tuple:
        """
        从歌名中提取括号中的信息

        区分两种类型的括号内容：
        1. 版本信息：(Remix)、(Live)、(Tiësto's AFTR:HRS remix) 等 - 作为专辑信息
        2. 说明性文字：(电影《xxx》主题曲)、(翻唱) 等 - 可去除或作为专辑补充

        Args:
            title: 原始歌名

        Returns:
            (clean_title, bracket_info) 元组
            - clean_title: 去除括号后的歌名
            - bracket_info: 括号中的内容（版本信息或说明性文字）
        """
        import re

        # 版本信息关键词（大小写不敏感）
        version_keywords = [
            'remix', 'mix', 'edit', 'version', 'live',
            'acoustic', 'instrumental', 'extended',
            'original', 'radio', 'club', 'dance',
            'studio', 'demo', 'alternate', 'bonus'
        ]

        # 匹配所有括号内容（中文和英文括号）
        pattern = r'[（(](.+?)[）)]'
        matches = re.findall(pattern, title)

        bracket_info = None
        clean_title = title

        if matches:
            # 检查每个匹配的括号内容
            for match in matches:
                match_lower = match.lower()

                # 检查是否包含版本关键词
                is_version_info = any(keyword in match_lower for keyword in version_keywords)

                # 检查是否是说明性文字（电影、电视剧等）
                is_descriptive = any(word in match for word in ['电影', '电视剧', '综艺', '动画', '网剧', '主题曲', '片头曲', '片尾曲', '翻唱'])

                if is_version_info or is_descriptive:
                    # 版本信息或说明性文字，提取出来
                    bracket_info = f"({match})"
                    # 从歌名中去除这个括号
                    clean_title = re.sub(r'[（(]' + re.escape(match) + r'[）)]', '', title).strip()
                    break

        return clean_title, bracket_info

    def _show_stats(self):
        """显示统计信息"""
        print(f"\n{'='*60}")
        print("处理完成！统计信息：")
        print(f"{'='*60}")
        print(f"总文件数: {self.stats['total']}")
        print(f"成功处理: {self.stats['success']} ✓")
        print(f"处理失败: {self.stats['failed']} ✗")
        print(f"已跳过: {self.stats['skipped']} ⊝")

        # 显示 AI 使用统计
        if self.stats.get('ai_used', 0) > 0:
            print(f"\n🤖 AI 使用统计:")
            print(f"  AI 查询次数: {self.stats['ai_used']}")
            print(f"  AI 成功次数: {self.stats['ai_success']}")
            success_rate = (self.stats['ai_success'] / self.stats['ai_used'] * 100) if self.stats['ai_used'] > 0 else 0
            print(f"  AI 成功率: {success_rate:.1f}%")

        print(f"{'='*60}\n")


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(
        description='MP3音乐标签规范化工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
使用示例:
  # 处理当前目录的所有MP3文件
  python mp3_labeler.py

  # 处理指定目录的MP3文件
  python mp3_labeler.py -d /path/to/music

  # 自动模式（跳过人工确认）
  python mp3_labeler.py -d /path/to/music --auto

  # 强制模式（重新处理已有标签的文件）
  python mp3_labeler.py -d /path/to/music --force

  # 处理单个文件
  python mp3_labeler.py -f song.mp3
        '''
    )

    parser.add_argument(
        '-d', '--directory',
        default='.',
        help='MP3文件所在目录（默认：当前目录）'
    )

    parser.add_argument(
        '-f', '--file',
        help='处理单个MP3文件'
    )

    parser.add_argument(
        '--auto',
        action='store_true',
        help='自动模式，跳过人工确认'
    )

    parser.add_argument(
        '--force',
        action='store_true',
        help='强制模式，重新处理已有标签的文件'
    )

    args = parser.parse_args()

    # 创建处理器
    labeler = MP3Labeler(auto_mode=args.auto, force_mode=args.force)

    # 处理文件或目录
    if args.file:
        # 处理单个文件
        if not os.path.exists(args.file):
            print(f"❌ 文件不存在: {args.file}")
            sys.exit(1)

        labeler.process_file(args.file)
        labeler._show_stats()

    else:
        # 处理整个目录
        if not os.path.exists(args.directory):
            print(f"❌ 目录不存在: {args.directory}")
            sys.exit(1)

        labeler.process_directory(args.directory)


if __name__ == '__main__':
    main()
