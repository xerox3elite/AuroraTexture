from setuptools import setup, find_packages
import pathlib

# Récupérer le contenu du README
here = pathlib.Path(__file__).parent.resolve()
readme_path = here / "README" / "README.md"
long_description = readme_path.read_text(encoding="utf-8")

setup(
    name="AuroraTextures",
    version="0.2.0",
    description="AuroraTextures - Resource Pack Editor for Minecraft",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="XRX (alias XeRoX)",
    license="MIT",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "Pillow>=10.0.0",
        "requests>=2.31.0",
        "PySide6>=6.7.0"
    ],
    entry_points={
        "console_scripts": [
            "auroratextures=main:main"
        ]
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.9",
)