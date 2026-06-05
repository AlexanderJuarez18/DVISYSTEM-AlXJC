"""
Setup script for building the Drone Monitor Pro executable.
"""

from setuptools import setup, find_packages
import os

# Read requirements
def read_requirements():
    with open("requirements.txt", "r") as f:
        return [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="drone-monitor-pro",
    version="1.0.0",
    description="Professional desktop application for DJI Matrice 4TD drone security monitoring",
    author="Drone Security Solutions",
    author_email="contact@dronesecurity.com",
    url="https://github.com/dronesecurity/drone-monitor-pro",
    packages=find_packages(),
    install_requires=read_requirements(),
    entry_points={
        "console_scripts": [
            "drone-monitor=drone_monitor.main:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: Microsoft :: Windows",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Security",
    ],
    python_requires=">=3.10",
)
