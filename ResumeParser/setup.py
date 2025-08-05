from setuptools import setup, find_packages

# Minimal shim for legacy tooling / editable installs
setup(
    name="resume-xtract",
    version="0.1.0",
    description="Resume parser and structured data extractor",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    author="IntelliPrep",
    author_email="opensource@intelliprep.ai",
    url="https://github.com/your-org/resume-xtract",
    license="MIT",
    packages=find_packages(exclude=("tests",)),
    python_requires=">=3.8",
    install_requires=[
        "PyMuPDF>=1.22.5",
        "python-docx>=1.0.0",
    ],
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)
