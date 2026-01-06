#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试专辑处理逻辑
"""

from mp3_labeler import MP3Labeler

def test_album_logic():
    """测试专辑字段的处理逻辑"""

    labeler = MP3Labeler(auto_mode=True)

    # 模拟不同的场景
    scenarios = [
        {
            'name': '场景1: Remix版本，有专辑信息',
            'bracket_info': '(Tiësto\'s AFTR:HRS remix)',
            'metadata_album': 'You Are the Reason',
            'expected': 'You Are the Reason (Tiësto\'s AFTR:HRS remix)'
        },
        {
            'name': '场景2: Remix版本，无专辑信息',
            'bracket_info': '(Dance Remix)',
            'metadata_album': None,
            'expected': '(Dance Remix)'
        },
        {
            'name': '场景3: 电影主题曲，有专辑信息',
            'bracket_info': '(电影《我要我们在一起》主题曲)',
            'metadata_album': '我要我们在一起 电影原声带',
            'expected': '我要我们在一起 电影原声带'
        },
        {
            'name': '场景4: 电影主题曲，无专辑信息',
            'bracket_info': '(电影《越来越好之村晚》主题曲)',
            'metadata_album': None,
            'expected': '(电影《越来越好之村晚》主题曲)'
        },
        {
            'name': '场景5: Live版本，有专辑信息',
            'bracket_info': '(Live)',
            'metadata_album': '演唱会现场',
            'expected': '演唱会现场 (Live)'
        },
    ]

    print("="*80)
    print("专辑处理逻辑测试")
    print("="*80)

    for scenario in scenarios:
        print(f"\n{'─'*80}")
        print(f"{scenario['name']}")
        print(f"括号内容: {scenario['bracket_info']}")
        print(f"元数据专辑: {scenario['metadata_album'] or '无'}")

        # 模拟逻辑
        bracket_info = scenario['bracket_info']
        album = scenario['metadata_album']

        # 判断是否是版本信息
        is_version_info = False
        if bracket_info:
            bracket_lower = bracket_info.lower()
            version_keywords = ['remix', 'mix', 'edit', 'version', 'live', 'acoustic', 'instrumental']
            is_version_info = any(keyword in bracket_lower for keyword in version_keywords)

        # 处理专辑信息
        if bracket_info:
            if is_version_info:
                # 版本信息：总是合并到专辑字段
                if album:
                    album = f"{album} {bracket_info}"
                else:
                    album = bracket_info
            else:
                # 说明性文字：只有在没有专辑信息时才使用
                if not album:
                    album = bracket_info

        print(f"最终专辑: {album}")
        print(f"预期结果: {scenario['expected']}")
        print(f"✓ 通过" if album == scenario['expected'] else "✗ 失败")

if __name__ == '__main__':
    test_album_logic()
