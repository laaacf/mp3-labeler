#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试文件重命名功能
"""

from filename_parser import FilenameParser
from mp3_labeler import MP3Labeler

def test_rename_logic():
    """测试重命名逻辑"""

    # 创建实例
    labeler = MP3Labeler(auto_mode=True)

    # 测试用例
    test_cases = [
        "01陈奕迅-稳稳的幸福(电影《越来越好之村晚》主题曲).mp3",
        "09张靓颖、韩庚 - 有多少爱可以重来.mp3",
        "莫文蔚-这世界那么多人 (电影《我要我们在一起》主题曲).mp3",
        "04辛晓琪 - 味道.MP3",
        "Calum Scott-You Are The Reason.mp3",
        "Lady Gaga-Lady Gaga, Bradley Cooper - Shallow.mp3",
    ]

    print("="*80)
    print("文件重命名功能测试")
    print("="*80)

    for filename in test_cases:
        print(f"\n{'─'*80}")
        print(f"原始文件名: {filename}")

        # 解析文件名
        parser = FilenameParser()
        parsed = parser.parse_filename(filename)

        print(f"解析歌手: {parsed['artist'] or '未识别'}")
        print(f"解析歌名: {parsed['title']}")

        # 提取括号内容（从原始文件名）
        original_name = filename.replace('.mp3', '').replace('.MP3', '')
        _, bracket_info = labeler._extract_bracket_info(original_name)

        print(f"括号内容: {bracket_info or '无'}")

        # 生成新文件名（使用解析后的歌名）
        if parsed['artist']:
            new_filename = labeler._generate_new_filename(parsed['artist'], parsed['title'], filename)
        else:
            print("  ⚠️  无法生成新文件名（缺少歌手信息）")
            continue

        print(f"新文件名: {new_filename}")

        # 验证新文件名规则
        print("\n验证:")
        print(f"  ✓ 去除数字序号: {'是' if not new_filename.split('.')[0][:1].isdigit() else '否'}")
        print(f"  ✓ 去除括号内容: {'是' if '(' not in new_filename and '（' not in new_filename else '否'}")
        print(f"  ✓ 格式规范: {'是' if '-' in new_filename or new_filename.count('-') == 1 else '否'}")

if __name__ == '__main__':
    test_rename_logic()
