from setuptools import find_packages, setup

setup(
    name="autonomous-self-driving-car",
    version="2.1.0",
    description="Lane detection (Canny+Hough) + PID steering controller (2023-2026)",
    author="Supriya Adapa",
    python_requires=">=3.9",
    packages=find_packages(exclude=["tests", "tests.*"]),
    install_requires=[
        "opencv-python>=4.6.0,<5.0.0",
        "numpy>=1.21.0",
    ],
    entry_points={"console_scripts": ["sdc-run=scripts.run_track:main"]},
)
