"""
KORRA AI Body Measurement SDK
Official Python SDK for the KORRA AI API
"""

from setuptools import setup, find_packages

setup(
    name="aiscan-sdk",
    version="1.0.0",
    author="KORRA AI",
    author_email="support@korra.work",
    description="Official Python SDK for KORRA AI Body Measurement API",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/korra-ai/aiscan-sdk-python",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.8",
    install_requires=[
        "requests>=2.28.0",
    ],
    extras_require={
        "async": ["aiohttp>=3.8.0"],
    },
    project_urls={
        "Bug Tracker": "https://github.com/korra-ai/aiscan-sdk-python/issues",
        "Documentation": "https://korra.work/docs",
        "Source": "https://github.com/korra-ai/aiscan-sdk-python",
    },
)
