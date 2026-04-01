from setuptools import setup, find_packages

setup(
    name="mahjong-agent",
    version="1.0.0",
    description="智能国标麻将AI Agent - 基于向听数分析、牌效率计算和蒙特卡洛模拟",
    author="bcefghj",
    author_email="bcefghj@163.com",
    url="https://github.com/bcefghj/mahjong-agent",
    packages=find_packages(),
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Topic :: Games/Entertainment :: Board Games",
    ],
)
