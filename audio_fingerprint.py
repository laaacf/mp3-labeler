#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
音频指纹识别模块
使用Acoustid API进行音频指纹识别
当文件名无法确定歌曲时使用
"""

import acoustid
from typing import Optional, Dict, List
import os


class AudioFingerprinter:
    """音频指纹识别器"""

    def __init__(self, api_key: Optional[str] = None):
        """
        初始化音频指纹识别器

        Args:
            api_key: Acoustid API密钥（默认使用公开密钥）
        """
        # Acoustid的公开API密钥（有限制，但可用于测试）
        self.api_key = api_key or 'aD7PVM1k'

    def identify_song(self, audio_file: str) -> Dict[str, any]:
        """
        通过音频指纹识别歌曲

        Args:
            audio_file: MP3文件路径

        Returns:
            识别结果字典：
            {
                'success': 是否成功,
                'title': 歌曲标题,
                'artist': 歌手名,
                'album': 专辑名,
                'year': 发行年份,
                'score': 匹配得分 (0-1),
                'confidence': 置信度,
                'candidates': 候选列表（可能有多个匹配）
            }
        """
        if not os.path.exists(audio_file):
            return {
                'success': False,
                'error': f'文件不存在: {audio_file}'
            }

        try:
            # 使用acoustid进行指纹识别
            # duration: 音频时长（秒）
            # fingerprint: 音频指纹
            results = acoustid.match(
                self.api_key,
                audio_file,
                parse=False
            )

            # 解析结果
            candidates = []
            for score, recording_id, title, artist in results:
                candidates.append({
                    'title': title,
                    'artist': artist,
                    'score': score,
                    'recording_id': recording_id
                })

            if not candidates:
                return {
                    'success': False,
                    'error': '未找到匹配的歌曲'
                }

            # 返回最佳匹配和所有候选
            best_match = candidates[0]

            return {
                'success': True,
                'title': best_match.get('title'),
                'artist': best_match.get('artist'),
                'score': best_match.get('score'),
                'confidence': self._calculate_confidence(best_match.get('score', 0)),
                'candidates': candidates
            }

        except Exception as e:
            return {
                'success': False,
                'error': f'音频识别失败: {str(e)}'
            }

    def _calculate_confidence(self, score: float) -> str:
        """
        根据匹配得分计算置信度

        Args:
            score: 匹配得分 (0-1)

        Returns:
            置信度级别 (high/medium/low)
        """
        if score >= 0.8:
            return 'high'
        elif score >= 0.5:
            return 'medium'
        else:
            return 'low'


# 测试代码
if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print("用法: python audio_fingerprint.py <mp3文件路径>")
        sys.exit(1)

    fingerprinter = AudioFingerprinter()
    result = fingerprinter.identify_song(sys.argv[1])

    if result['success']:
        print("✓ 识别成功！")
        print(f"歌名: {result['title']}")
        print(f"歌手: {result['artist']}")
        print(f"得分: {result['score']:.2f}")
        print(f"置信度: {result['confidence']}")
        print(f"\n共有 {len(result['candidates'])} 个候选结果")
    else:
        print(f"✗ 识别失败: {result['error']}")
