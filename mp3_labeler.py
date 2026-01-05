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
from lyrics_fetcher import LyricsFetcher
from id3_handler import ID3Handler
from human_review import HumanReviewer


class MP3Labeler:
    """MP3标签规范化处理器"""

    def __init__(self, auto_mode: bool = False, force_mode: bool = False):
        """
        初始化MP3标签处理器

        Args:
            auto_mode: 自动模式（跳过人工审核）
            force_mode: 强制模式（重新处理已有标签的文件）
        """
        self.auto_mode = auto_mode
        self.force_mode = force_mode

        # 初始化各个模块
        self.parser = FilenameParser()
        self.fingerprinter = AudioFingerprinter()
        self.metadata_fetcher = MetadataFetcher()
        self.lyrics_fetcher = LyricsFetcher()
        self.id3_handler = ID3Handler()
        self.reviewer = HumanReviewer()

        # 统计信息
        self.stats = {
            'total': 0,
            'success': 0,
            'failed': 0,
            'skipped': 0
        }

    def process_directory(self, directory: str):
        """
        批量处理目录下的所有MP3文件

        Args:
            directory: 目录路径
        """
        # 查找所有MP3文件
        mp3_files = list(Path(directory).glob('**/*.mp3'))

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

        # 步骤1: 从文件名提取信息
        print("\n[1/6] 从文件名提取信息...")
        parsed_info = self.parser.parse_filename(filename)

        print(f"  歌名: {parsed_info['title']}")
        print(f"  歌手: {parsed_info['artist'] or '未识别'}")
        print(f"  置信度: {parsed_info['confidence']}")

        # 如果置信度低，尝试音频指纹识别
        title = parsed_info['title']
        artist = parsed_info['artist']

        if parsed_info['confidence'] == 'low':
            print("\n[2/6] 文件名识别置信度低，尝试音频指纹识别...")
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

        # 步骤3: 获取完整元数据
        print(f"\n[3/6] 获取完整元数据...")
        metadata = self.metadata_fetcher.search_metadata(title, artist)

        # 初始化封面相关变量
        cover_data = None
        cover_mime = None

        if metadata['success']:
            print(f"  专辑: {metadata['album'] or '未知'}")
            print(f"  年份: {metadata['year'] or '未知'}")
            print(f"  风格: {metadata['genre'] or '未知'}")
            print(f"  音轨: {metadata['track_number'] or '未知'}")
        else:
            print(f"  ⚠️  元数据获取失败: {metadata.get('error', '未知错误')}")
            # 使用已有信息
            metadata = {
                'title': title,
                'artist': artist,
                'album': None,
                'year': None,
                'genre': None,
                'track_number': None
            }

        # 步骤4: 获取歌词
        print(f"\n[4/6] 获取歌词...")
        lyrics_result = self.lyrics_fetcher.fetch_lyrics(title, artist or '')

        if lyrics_result['success']:
            print(f"  ✓ 歌词获取成功（来源: {lyrics_result['source']}）")
            lyrics = lyrics_result['plain_lyrics']
        else:
            print(f"  ⚠️  歌词获取失败")
            lyrics = None

        # 步骤5: 下载封面图片
        print(f"\n[5/6] 下载专辑封面...")

        if metadata.get('cover_url'):
            cover_data = self.metadata_fetcher.download_cover_image(metadata['cover_url'])

            if cover_data:
                cover_mime = self.metadata_fetcher.get_image_mime_type(cover_data)
                print(f"  ✓ 封面下载成功（格式: {cover_mime}）")
            else:
                print(f"  ⚠️  封面下载失败")
        else:
            print(f"  ⚠️  未找到封面URL")

        # 步骤6: 让用户确认并写入标签
        print(f"\n[6/6] 准备写入ID3标签...")

        # 组装元数据
        final_metadata = {
            'title': metadata.get('title') or title,
            'artist': metadata.get('artist') or artist,
            'album': metadata.get('album'),
            'year': metadata.get('year'),
            'genre': metadata.get('genre'),
            'track': metadata.get('track_number'),
            'lyrics': lyrics
        }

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

    def _show_stats(self):
        """显示统计信息"""
        print(f"\n{'='*60}")
        print("处理完成！统计信息：")
        print(f"{'='*60}")
        print(f"总文件数: {self.stats['total']}")
        print(f"成功处理: {self.stats['success']} ✓")
        print(f"处理失败: {self.stats['failed']} ✗")
        print(f"已跳过: {self.stats['skipped']} ⊝")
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
