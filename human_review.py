#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
人工审核交互模块
当自动识别无法确定歌曲时，提供交互式界面供人工确认
"""

from typing import Dict, List, Optional
import sys


class HumanReviewer:
    """人工审核器"""

    def __init__(self):
        """初始化人工审核器"""

    def review_candidates(self, filename: str, candidates: List[Dict]) -> Optional[Dict]:
        """
        让用户从候选结果中选择正确的一首

        Args:
            filename: 文件名
            candidates: 候选歌曲列表

        Returns:
            选中的候选信息，如果用户跳过则返回None
        """
        print(f"\n{'='*60}")
        print(f"文件: {filename}")
        print(f"{'='*60}")
        print("请从以下候选中选择正确的一首：\n")

        # 显示候选列表
        for idx, candidate in enumerate(candidates, 1):
            print(f"[{idx}] {candidate.get('title', '未知标题')} - {candidate.get('artist', '未知歌手')}")
            if candidate.get('album'):
                print(f"    专辑: {candidate['album']}")
            if candidate.get('score'):
                print(f"    匹配度: {candidate['score']:.2f}")
            print()

        print(f"[0] 跳过此文件")
        print("[s] 手动输入")

        while True:
            try:
                choice = input("\n请选择 [0-{} 或 s]: ".format(len(candidates))).strip()

                # 跳过
                if choice == '0':
                    return None

                # 手动输入
                if choice.lower() == 's':
                    return self._manual_input()

                # 选择候选
                idx = int(choice)
                if 1 <= idx <= len(candidates):
                    return candidates[idx - 1]

                print("❌ 无效的选择，请重新输入")

            except (ValueError, KeyboardInterrupt):
                print("\n❌ 无效的输入")
                return None

    def confirm_metadata(self, metadata: Dict) -> Dict:
        """
        让用户确认元数据是否正确

        Args:
            metadata: 元数据字典

        Returns:
            确认后的元数据
        """
        print(f"\n{'='*60}")
        print("请确认以下信息：")
        print(f"{'='*60}\n")

        print(f"歌名: {metadata.get('title', '(空)')}")
        print(f"歌手: {metadata.get('artist', '(空)')}")
        print(f"专辑: {metadata.get('album', '(空)')}")
        print(f"年份: {metadata.get('year', '(空)')}")
        print(f"风格: {metadata.get('genre', '(空)')}")
        print(f"音轨: {metadata.get('track', '(空)')}")
        print(f"备注: {metadata.get('comment', '(空)')}")

        print("\n[y] 确认并写入")
        print("[m] 修改信息")
        print("[s] 跳过此文件")

        while True:
            choice = input("\n请选择 [y/m/s]: ").strip().lower()

            if choice == 'y':
                return metadata
            elif choice == 'm':
                return self._manual_input()
            elif choice == 's':
                return None
            else:
                print("❌ 无效的选择，请重新输入")

    def _manual_input(self) -> Optional[Dict]:
        """
        手动输入歌曲信息

        Returns:
            手动输入的元数据
        """
        print("\n请手动输入歌曲信息（留空表示未知）：")

        try:
            title = input("歌名: ").strip()
            if not title:
                print("❌ 歌名不能为空")
                return None

            artist = input("歌手: ").strip() or None
            album = input("专辑: ").strip() or None
            year = input("年份: ").strip() or None
            genre = input("风格: ").strip() or None
            track = input("音轨号: ").strip() or None

            return {
                'title': title,
                'artist': artist,
                'album': album,
                'year': year,
                'genre': genre,
                'track_number': track
            }

        except (KeyboardInterrupt, EOFError):
            print("\n\n❌ 输入已取消")
            return None

    def ask_retry_fingerprint(self, filename: str, error_msg: str) -> bool:
        """
        当音频指纹识别失败时，询问用户是否重试

        Args:
            filename: 文件名
            error_msg: 错误信息

        Returns:
            是否重试
        """
        print(f"\n{'='*60}")
        print(f"文件: {filename}")
        print(f"{'='*60}")
        print(f"⚠️  音频指纹识别失败: {error_msg}")
        print("\n[r] 重试")
        print("[m] 手动输入")
        print("[s] 跳过此文件")

        while True:
            choice = input("\n请选择 [r/m/s]: ").strip().lower()

            if choice == 'r':
                return True
            elif choice == 'm':
                return False  # 返回False，调用者应该使用手动输入
            elif choice == 's':
                return None
            else:
                print("❌ 无效的选择，请重新输入")


# 测试代码
if __name__ == '__main__':
    reviewer = HumanReviewer()

    # 模拟候选数据
    candidates = [
        {
            'title': '十年',
            'artist': '陈奕迅',
            'album': '黑·白·灰',
            'score': 0.95
        },
        {
            'title': '十年',
            'artist': '陈奕迅',
            'album': 'Great Hits',
            'score': 0.85
        }
    ]

    result = reviewer.review_candidates("test.mp3", candidates)

    if result:
        print("\n✓ 已选择:", result['title'], "-", result['artist'])
    else:
        print("\n✗ 已跳过")
