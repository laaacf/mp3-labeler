#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ID3标签读写模块
使用ID3v2.3标准，UTF-16编码
读取和写入MP3文件的ID3标签
"""

from mutagen.id3 import ID3, TIT2, TPE1, TALB, TCON, TDRC, TRCK, USLT, TORY, TYER, APIC, COMM
from mutagen.mp3 import MP3
from typing import Dict, Optional, List
import os


class ID3Handler:
    """ID3标签处理器"""

    def __init__(self):
        """初始化ID3处理器"""
        self.encoding = 3  # 3 = UTF-16 (with BOM)

    def read_tags(self, mp3_file: str) -> Dict[str, Optional[str]]:
        """
        读取MP3文件的ID3标签

        Args:
            mp3_file: MP3文件路径

        Returns:
            标签字典：
            {
                'title': 歌曲标题,
                'artist': 歌手,
                'album': 专辑,
                'genre': 音乐风格,
                'year': 年份,
                'track': 音轨号,
                'lyrics': 歌词,
                'comment': 备注
            }
        """
        if not os.path.exists(mp3_file):
            raise FileNotFoundError(f'文件不存在: {mp3_file}')

        try:
            # 尝试加载现有的ID3标签
            audio = MP3(mp3_file)
            tags = {
                'title': None,
                'artist': None,
                'album': None,
                'genre': None,
                'year': None,
                'track': None,
                'lyrics': None,
                'comment': None
            }

            # 读取各个标签字段
            if audio.tags:
                # 标题
                if 'TIT2' in audio:
                    tags['title'] = str(audio['TIT2'])

                # 歌手
                if 'TPE1' in audio:
                    tags['artist'] = str(audio['TPE1'])

                # 专辑
                if 'TALB' in audio:
                    tags['album'] = str(audio['TALB'])

                # 风格
                if 'TCON' in audio:
                    tags['genre'] = str(audio['TCON'])

                # 年份
                if 'TDRC' in audio:
                    tags['year'] = str(audio['TDRC'])
                elif 'TYER' in audio:
                    tags['year'] = str(audio['TYER'])

                # 音轨号
                if 'TRCK' in audio:
                    tags['track'] = str(audio['TRCK'])

                # 歌词
                if 'USLT::eng' in audio:
                    tags['lyrics'] = str(audio['USLT::eng'])
                elif 'USLT' in audio:
                    # 处理不带语言代码的USLT帧
                    for uslt in audio.getall('USLT'):
                        if uslt.text:
                            tags['lyrics'] = str(uslt.text[0])
                            break

                # 备注
                if 'COMM::eng' in audio:
                    tags['comment'] = str(audio['COMM::eng'])
                elif 'COMM' in audio:
                    # 处理不带语言代码的COMM帧
                    for comm in audio.getall('COMM'):
                        if comm.text:
                            tags['comment'] = str(comm.text[0])
                            break

            return tags

        except Exception as e:
            raise Exception(f'读取ID3标签失败: {str(e)}')

    def write_tags(self, mp3_file: str, metadata: Dict[str, Optional[str]], cover_data: Optional[bytes] = None, cover_mime: Optional[str] = None) -> bool:
        """
        写入ID3标签到MP3文件

        Args:
            mp3_file: MP3文件路径
            metadata: 元数据字典，包含以下字段（可选）：
                - title: 歌曲标题
                - artist: 歌手
                - album: 专辑
                - genre: 音乐风格
                - year: 年份
                - track: 音轨号
                - lyrics: 歌词（纯文本或LRC格式）
                - comment: 备注
            cover_data: 封面图片二进制数据（可选）
            cover_mime: 封面图片MIME类型（如 'image/jpeg'）（可选）

        Returns:
            是否成功写入
        """
        if not os.path.exists(mp3_file):
            raise FileNotFoundError(f'文件不存在: {mp3_file}')

        try:
            # 加载或创建ID3标签
            try:
                audio = MP3(mp3_file)
                if audio.tags is None:
                    audio.tags = ID3()
            except:
                audio = MP3(mp3_file, ID3=ID3)

            tags = audio.tags

            # 写入标题
            if metadata.get('title'):
                tags['TIT2'] = TIT2(encoding=self.encoding, text=metadata['title'])

            # 写入歌手
            if metadata.get('artist'):
                tags['TPE1'] = TPE1(encoding=self.encoding, text=metadata['artist'])

            # 写入专辑
            if metadata.get('album'):
                tags['TALB'] = TALB(encoding=self.encoding, text=metadata['album'])

            # 写入风格
            if metadata.get('genre'):
                tags['TCON'] = TCON(encoding=self.encoding, text=metadata['genre'])

            # 写入年份
            if metadata.get('year'):
                # TDRC是ID3v2.4的标准帧，但兼容ID3v2.3
                tags['TDRC'] = TDRC(encoding=self.encoding, text=metadata['year'])

            # 写入音轨号
            if metadata.get('track'):
                tags['TRCK'] = TRCK(encoding=self.encoding, text=metadata['track'])

            # 写入歌词
            if metadata.get('lyrics'):
                # 使用USLT帧（非同步歌词）
                # 如果是LRC格式，建议保存为单独的.lrc文件
                lyrics = metadata['lyrics']
                tags['USLT:eng'] = USLT(
                    encoding=self.encoding,
                    lang='eng',
                    desc='',
                    text=lyrics
                )

            # 写入备注
            if metadata.get('comment'):
                tags['COMM:eng'] = COMM(
                    encoding=self.encoding,
                    lang='eng',
                    desc='',
                    text=metadata['comment']
                )

            # 写入封面图片
            if cover_data and cover_mime:
                # 删除所有现有的封面帧
                tags.delall('APIC')

                # 添加新的封面帧
                tags['APIC'] = APIC(
                    encoding=3,  # UTF-8
                    mime=cover_mime,
                    type=3,  # 3 = cover front（封面）
                    desc='',
                    data=cover_data
                )

            # 保存修改
            audio.save(v2_version=3)  # 使用ID3v2.3

            return True

        except Exception as e:
            raise Exception(f'写入ID3标签失败: {str(e)}')

    def has_valid_tags(self, mp3_file: str) -> bool:
        """
        检查MP3文件是否有有效的ID3标签

        Args:
            mp3_file: MP3文件路径

        Returns:
            是否有有效标签
        """
        try:
            tags = self.read_tags(mp3_file)

            # 至少要有标题和歌手
            return bool(tags.get('title') or tags.get('artist'))

        except:
            return False

    def fix_encoding(self, mp3_file: str) -> bool:
        """
        修复ID3标签编码问题
        将乱码标签转换为UTF-16

        Args:
            mp3_file: MP3文件路径

        Returns:
            是否修复成功
        """
        try:
            # 读取现有标签
            tags = self.read_tags(mp3_file)

            # 重新写入（自动使用正确的编码）
            return self.write_tags(mp3_file, tags)

        except Exception as e:
            print(f'修复编码失败: {str(e)}')
            return False


# 测试代码
if __name__ == '__main__':
    import sys

    handler = ID3Handler()

    if len(sys.argv) >= 2:
        mp3_file = sys.argv[1]

        print(f"读取ID3标签: {mp3_file}\n")
        tags = handler.read_tags(mp3_file)

        print("当前标签：")
        for key, value in tags.items():
            print(f"  {key}: {value or '(空)'}")

        # 检查是否有有效标签
        if handler.has_valid_tags(mp3_file):
            print("\n✓ 文件有有效的ID3标签")
        else:
            print("\n✗ 文件缺少有效标签")

    else:
        print("用法: python id3_handler.py <mp3文件路径>")
