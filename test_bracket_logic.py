#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试括号内容提取逻辑
"""

from mp3_labeler import MP3Labeler

def test_bracket_extraction():
    """测试括号提取逻辑"""

    labeler = MP3Labeler(auto_mode=True)

    # 测试用例
    test_cases = [
        "You Are the Reason (Tiësto's AFTR:HRS remix)",
        "这世界那么多人(电影《我要我们在一起》主题曲)",
        "稳稳的幸福(电影《越来越好之村晚》主题曲)",
        "某首歌(Live)",
        "某首歌(Remix)",
        "某首歌 (Acoustic Version)",
    ]

    print("="*80)
    print("括号内容提取测试")
    print("="*80)

    for title in test_cases:
        print(f"\n{'─'*80}")
        print(f"原始输入: {title}")

        # 提取括号内容
        clean_title, bracket_info = labeler._extract_bracket_info(title)

        print(f"清理后歌名: {clean_title}")
        print(f"括号内容: {bracket_info or '无'}")
        print(f"\n验证:")
        print(f"  ✓ 歌名已去除括号: {'是' if '(' not in clean_title and '（' not in clean_title else '否'}")

if __name__ == '__main__':
    test_bracket_extraction()
