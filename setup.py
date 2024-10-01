from setuptools import setup, find_packages

with open("README.md") as f:
    long_description = f.read()

setup(
    name="taskflow",
    version="0.1.0",
    packages=find_packages(exclude=["tests*"]),
    python_requires=">=3.8",
    install_requires=[
        "click>=8.1.0",
        "rich>=12.0.0",
        "sqlalchemy>=1.4.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=22.0.0",
            "flake8>=5.0.0",
            "mypy>=0.991",
            "pre-commit>=2.20.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "tf=taskflow.cli:main",
        ],
    },
    author="Taskflow Contributors",
    author_email="dev@taskflow.io",
    description="A command-line task management tool for development teams",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Pittsburgh-Steelers-Fans/taskflow",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Environment :: Console",
        "Topic :: Utilities",
    ],
)
