from setuptools import setup, find_packages

setup(
    name="texas-holdem-agent",
    version="1.0.0",
    author="bcefghj",
    author_email="bcefghj@163.com",
    description="A sophisticated Texas Hold'em Poker AI Agent using Monte Carlo simulation and adaptive strategy",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/bcefghj/texas-holdem-agent",
    packages=find_packages(),
    python_requires=">=3.8",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Games/Entertainment",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
)
