from setuptools import setup, find_packages

setup(
    name="phantomux",
    version="1.3.0",
    description="A standalone Python load-testing tool inspired by Gatling",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="Antigravity",
    packages=find_packages(),
    install_requires=[
        "aiohttp>=3.8.0",
        "typer>=0.9.0",
        "rich>=13.0.0",
        "fastapi>=0.100.0",
        "uvicorn>=0.20.0",
        "websockets>=11.0",
        "httpx>=0.24.0",
        "pydantic>=2.0.0",
        "questionary>=2.0.0",
        "jinja2>=3.0.0",
        "openpyxl>=3.1.0",
    ],
    extras_require={
        "linux": ["uvloop>=0.17.0"],
    },
    entry_points={
        "console_scripts": [
            "phantomux=phantomux.main:app",
        ],
    },
    python_requires=">=3.8",
)
