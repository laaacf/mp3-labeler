#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置管理模块
处理项目配置的读取、保存和验证
"""

import os
import json
from pathlib import Path
from typing import Dict, Optional


class ConfigHandler:
    """配置管理器"""

    def __init__(self, config_file: str = 'config.json'):
        """
        初始化配置管理器

        Args:
            config_file: 配置文件路径
        """
        self.config_file = config_file
        self.config = {}
        self.config_dir = Path.cwd()

    def load_config(self) -> Dict[str, any]:
        """
        加载配置文件

        Returns:
            配置字典
        """
        config_path = Path(self.config_dir) / self.config_file

        # 如果配置文件不存在，返回空配置
        if not config_path.exists():
            return {}

        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
            return self.config
        except Exception as e:
            print(f"⚠️  警告: 读取配置文件失败: {str(e)}")
            return {}

    def save_config(self, config: Dict[str, any]) -> bool:
        """
        保存配置到文件

        Args:
            config: 配置字典

        Returns:
            是否保存成功
        """
        try:
            config_path = Path(self.config_dir) / self.config_file

            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)

            self.config = config
            return True

        except Exception as e:
            print(f"❌ 保存配置文件失败: {str(e)}")
            return False

    def get_api_key(self, service: str) -> Optional[str]:
        """
        获取指定服务的 API Key

        Args:
            service: 服务名称（如 'gemini', 'openai' 等）

        Returns:
            API Key，如果不存在则返回 None
        """
        self.load_config()
        return self.config.get(f'{service}_api_key')

    def setup_gemini_api_key(self) -> Optional[str]:
        """
        引导用户设置 Gemini API Key

        Returns:
            API Key，如果设置失败则返回 None
        """
        print("\n" + "="*60)
        print("🔑 Gemini API Key 配置向导")
        print("="*60)
        print("\n这是您第一次使用 AI 元数据获取功能。")
        print("请按照以下步骤获取免费的 Gemini API Key：\n")

        print("📌 步骤：")
        print("1. 访问：https://aistudio.google.com/app/apikey")
        print("2. 点击 'Create new API key' 或 '创建新的 API 密钥'")
        print("3. 创建新项目（如果还没有）")
        print("4. 复制生成的 API Key")
        print("\n💡 免费额度：每分钟 15 次调用，个人使用完全够用\n")

        print("="*60)

        # 循环直到用户输入有效的 API Key 或选择跳过
        while True:
            print("\n请输入您的 Gemini API Key（或输入 'skip' 跳过）:")
            print("提示: API Key 格式类似 AIzaSyXXXXXXXXXXXXXXX")

            api_key = input("\n> ").strip()

            # 用户选择跳过
            if api_key.lower() == 'skip':
                print("\n⚠️  已跳过 API Key 配置")
                print("   如需后续配置，请运行: python config_handler.py")
                return None

            # 验证 API Key 格式
            if not self._validate_gemini_key(api_key):
                print("\n❌ API Key 格式不正确，请重新输入")
                print("   正确格式示例: AIzaSyXXXXXXXXXXXXXXX")
                continue

            # 测试 API Key 是否有效
            print("\n正在验证 API Key...")
            if self._test_gemini_key(api_key):
                # 保存到配置文件
                config = self.load_config()
                config['gemini_api_key'] = api_key
                config['gemini_enabled'] = True

                if self.save_config(config):
                    print("\n✅ API Key 配置成功！已保存到 config.json")
                    print(f"   配置文件位置: {Path(self.config_dir) / self.config_file}")

                    # 将配置文件加入 .gitignore（如果还没有）
                    self._add_to_gitignore()

                    return api_key
                else:
                    print("\n⚠️  API Key 验证成功，但保存配置文件失败")
                    choice = input("是否继续使用此 API Key（本次会话有效）？(y/n): ").strip().lower()
                    if choice == 'y':
                        return api_key
                    else:
                        return None
            else:
                print("\n❌ API Key 验证失败，请检查是否正确")
                retry = input("是否重新输入？(y/n): ").strip().lower()
                if retry != 'y':
                    return None

    def _validate_gemini_key(self, api_key: str) -> bool:
        """
        验证 Gemini API Key 格式

        Args:
            api_key: API Key

        Returns:
            格式是否有效
        """
        # Gemini API Key 通常以 "AIza" 开头，长度约 39 个字符
        if not api_key or len(api_key) < 30:
            return False

        # 基本格式检查
        if not api_key.startswith('AIza'):
            return False

        return True

    def _test_gemini_key(self, api_key: str) -> bool:
        """
        测试 Gemini API Key 是否有效

        Args:
            api_key: API Key

        Returns:
            是否有效
        """
        try:
            import requests

            url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                return True
            else:
                print(f"   错误代码: {response.status_code}")
                return False

        except Exception as e:
            print(f"   验证失败: {str(e)}")
            return False

    def _add_to_gitignore(self):
        """将配置文件添加到 .gitignore"""
        gitignore_path = Path(self.config_dir) / '.gitignore'

        try:
            # 读取现有内容
            if gitignore_path.exists():
                with open(gitignore_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            else:
                content = ""

            # 检查是否已经包含配置文件
            if self.config_file in content:
                return

            # 添加配置文件到 .gitignore
            with open(gitignore_path, 'a', encoding='utf-8') as f:
                f.write(f'\n# API Keys and sensitive configuration\n{self.config_file}\n')

            print(f"   已将 {self.config_file} 添加到 .gitignore")

        except Exception as e:
            print(f"   警告: 更新 .gitignore 失败: {str(e)}")


# 命令行工具
def main():
    """配置管理命令行工具"""
    import sys

    print("\n" + "="*60)
    print("🔧 MP3-Labeler 配置管理工具")
    print("="*60 + "\n")

    handler = ConfigHandler()

    # 检查是否有现有配置
    config = handler.load_config()

    if config.get('gemini_api_key'):
        print("✅ 检测到已配置的 Gemini API Key")
        print(f"   API Key: {config['gemini_api_key'][:10]}...{config['gemini_api_key'][-4:]}")

        choice = input("\n是否重新配置？(y/n): ").strip().lower()

        if choice == 'y':
            handler.setup_gemini_api_key()
        else:
            print("\n配置未更改")
    else:
        print("未检测到 Gemini API Key 配置")
        handler.setup_gemini_api_key()

    print("\n" + "="*60)
    print("配置完成！")
    print("="*60 + "\n")


if __name__ == '__main__':
    main()
