"""
语言配置

通过环境变量 MILETALK_LANGUAGE 控制，支持 "zh"（中文）和 "en"（英文）。
"""
import os

LANGUAGE = os.getenv("MILETALK_LANGUAGE", "zh")
