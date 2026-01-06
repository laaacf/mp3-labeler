#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名解析模块
从MP3文件名中提取歌曲信息
支持格式：
1. "歌手-歌名" 或 "歌名-歌手"
2. "数字. 歌名" (如 "01. 等你等到我心痛")
3. "数字. 歌手-歌名"
4. 纯歌名或纯歌手名
"""

import re
from typing import Optional, Dict, List


class FilenameParser:
    """文件名解析器"""

    def __init__(self):
        # 常见分隔符
        self.separators = ['-', '—', '_', '–', '｜']

    def parse_filename(self, filename: str) -> Dict[str, Optional[str]]:
        """
        解析文件名，提取歌曲信息

        Args:
            filename: MP3文件名（不包含路径和扩展名）

        Returns:
            包含歌曲信息的字典：
            {
                'title': 歌曲标题,
                'artist': 歌手名,
                'confidence': 置信度 (high/medium/low),
                'original': 原始文件名
            }
        """
        # 移除.mp3或.MP3扩展名
        name = filename.replace('.mp3', '').replace('.MP3', '').strip()

        # 尝试不同的解析模式
        result = self._try_pattern_with_number(name)
        if result:
            # 清理歌名：去除括号中的说明性文字
            result['title'] = self._clean_title(result['title'])
            return result

        result = self._try_pattern_with_separator(name)
        if result:
            # 清理歌名：去除括号中的说明性文字
            result['title'] = self._clean_title(result['title'])
            return result

        # 无法解析，返回原始文件名
        return {
            'title': self._clean_title(name),
            'artist': None,
            'confidence': 'low',
            'original': name
        }

    def _clean_title(self, title: str) -> str:
        """
        清理歌名，去除说明性文字

        去除的括号内容类型：
        1. 电影主题曲说明： (电影《xxx》主题曲)
        2. 电视剧说明： (电视剧《xxx》主题曲)
        3. 综艺节目： (综艺《xxx》主题曲)
        4. 其他说明： (翻唱)、(Live)等

        Args:
            title: 原始歌名

        Returns:
            清理后的歌名
        """
        import re

        # 去除各种括号中的说明性文字
        # 包括：中文括号（）和英文括号()
        patterns = [
            r'[（(](电影|电视剧|综艺|动画|网剧| OST|主题曲|片头曲|片尾曲|翻唱|Live|现场版|Remix|版本).*?[）)]',
            r'[（(].*?[）)]$',  # 如果整个括号在结尾，直接去除
        ]

        cleaned = title
        for pattern in patterns:
            cleaned = re.sub(pattern, '', cleaned)

        # 去除多余的空格
        cleaned = cleaned.strip()

        # 如果是纯空格，返回原标题
        if not cleaned:
            return title

        return cleaned

    def _try_pattern_with_number(self, filename: str) -> Optional[Dict]:
        """
        尝试解析带数字序号的格式
        如: "01. 等你等到我心痛" 或 "01. 陈奕迅-十年"
        """
        # 匹配开头的数字序号
        pattern = r'^(\d+)[\.\s]+(.+)$'
        match = re.match(pattern, filename)

        if match:
            track_num = match.group(1)
            remaining = match.group(2).strip()

            # 尝试从剩余部分提取歌手和歌名
            result = self._split_by_separator(remaining)

            if result['title'] and result['artist']:
                return {
                    'title': self._clean_title(result['title']),
                    'artist': result['artist'],
                    'confidence': 'high',
                    'original': filename
                }

            # 只有歌名
            return {
                'title': self._clean_title(remaining),
                'artist': None,
                'confidence': 'medium',
                'original': filename
            }

        return None

    def _try_pattern_with_separator(self, filename: str) -> Optional[Dict]:
        """
        尝试解析带分隔符的格式
        如: "陈奕迅-十年" 或 "十年-陈奕迅"
        """
        result = self._split_by_separator(filename)

        if result['title'] and result['artist']:
            return {
                'title': self._clean_title(result['title']),
                'artist': result['artist'],
                'confidence': 'high',
                'original': filename
            }

        # 只有歌名或歌手
        if result['title']:
            return {
                'title': self._clean_title(result['title']),
                'artist': None,
                'confidence': 'medium',
                'original': filename
            }

        return None

    def _split_by_separator(self, text: str) -> Dict[str, Optional[str]]:
        """
        使用分隔符分割文本
        判断哪部分是歌手，哪部分是歌名

        改进的判断逻辑：
        1. 默认格式：歌手-歌名（这是最常见的格式）
        2. 歌手名特征：通常较短（2-15个字符）
        3. 歌名特征：可能包含括号、书名号等
        4. 英文歌名通常较长
        """
        for sep in self.separators:
            if sep in text:
                parts = text.split(sep)
                parts = [p.strip() for p in parts if p.strip()]

                # 处理多个分隔符的情况
                if len(parts) > 2:
                    # 尝试最后两个部分作为"歌手-歌名"
                    # 例如：["Lady Gaga", "Lady Gaga, Bradley Cooper", "Shallow"]
                    # 应该识别为：歌手="Lady Gaga, Bradley Cooper", 歌名="Shallow"
                    last_two = parts[-2:]
                    part1, part2 = last_two[0], last_two[1]

                    # 检查part1是否包含逗号（多个歌手）或 & 符号
                    if ',' in part1 or '、' in part1 or '&' in part1:
                        return {
                            'title': part2,
                            'artist': part1
                        }

                    # 如果part2很短（可能是单个英文歌名）且part1较长
                    # 例如：Shallow, Hello等
                    if len(part2) < 20 and len(part1) > len(part2):
                        return {
                            'title': part2,
                            'artist': part1
                        }

                    # 如果part2包含括号等，则parts[:-1]是歌手，parts[-1]是歌名
                    if any(char in part2 for char in ['（', '）', '(', ')', '《', '》', '[', ']']):
                        potential_artist = ', '.join(parts[:-1])
                        return {
                            'title': part2,
                            'artist': potential_artist
                        }

                if len(parts) >= 2:
                    part1, part2 = parts[0], parts[1]

                    # 去除part1开头的数字序号（如"01陈奕迅" -> "陈奕迅"）
                    part1_clean = re.sub(r'^\d+', '', part1).strip()

                    # 判断规则1：如果part1以数字开头，则part1很可能是歌手
                    # （格式：数字. 歌手-歌名）
                    if part1 != part1_clean:
                        # part1有数字前缀，说明是"歌手-歌名"格式
                        return {
                            'title': part2,
                            'artist': part1_clean
                        }

                    # 判断规则2：part1包含多个歌手（逗号分隔）
                    if ',' in part1 or '、' in part1 or '&' in part1:
                        return {
                            'title': part2,
                            'artist': part1
                        }

                    # 判断规则3：基于长度的启发式判断
                    # 歌手名通常在2-15个字符之间
                    len1 = len(part1)
                    len2 = len(part2)

                    # 如果part1明显更短（2-15字符）且part2较短（可能是单个英文歌名）
                    if 2 <= len1 <= 15 and len2 < 20:
                        return {
                            'title': part2,
                            'artist': part1
                        }

                    # 判断规则4：如果part2包含明显的歌名特征（括号、书名号等）
                    # 则part2是歌名，part1是歌手
                    if any(char in part2 for char in ['（', '）', '(', ')', '《', '》', '[', ']']):
                        return {
                            'title': part2,
                            'artist': part1
                        }

                    # 判断规则5：如果part2是纯英文且较长，则可能是歌名
                    # 英文歌名通常比歌手名长
                    if part2.encode('utf-8').isascii() and len2 > len1:
                        return {
                            'title': part2,
                            'artist': part1
                        }

                    # 默认：使用"歌手-歌名"格式（part1是歌手）
                    return {
                        'title': part2,
                        'artist': part1
                    }

        # 没有分隔符，返回原始文本作为歌名
        return {
            'title': text,
            'artist': None
        }


# 测试代码
if __name__ == '__main__':
    parser = FilenameParser()

    # 测试用例
    test_cases = [
        "陈奕迅-十年.mp3",
        "十年-陈奕迅.mp3",
        "01. 等你等到我心痛.mp3",
        "01. 张学友-吻别.mp3",
        "青花瓷.mp3",
        "周杰伦_晴天.mp3",
        # 用户文件中的实际案例
        "Calum Scott-You Are The Reason.mp3",
        "09张靓颖、韩庚 - 有多少爱可以重来.mp3",
        "01陈奕迅-稳稳的幸福(电影《越来越好之村晚》主题曲).mp3",
        "程响-可能.mp3",
        "莫文蔚-这世界那么多人 (电影《我要我们在一起》主题曲).mp3"
    ]

    print("文件名解析测试：\n")
    print("="*80)
    for case in test_cases:
        result = parser.parse_filename(case)
        print(f"文件名: {case}")
        print(f"  ✓ 歌名: {result['title']}")
        print(f"  ✓ 歌手: {result['artist'] or '未识别'}")
        print(f"  置信度: {result['confidence']}")
        print("-"*80)
