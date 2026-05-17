"""QSAFE-Net: Quantum Self-Attention Flow Encoder Network for cross-dataset NIDS."""
from setuptools import setup, find_packages
from pathlib import Path

readme = Path(__file__).parent / "README.md"
long_description = readme.read_text(encoding="utf-8") if readme.exists() else ""

setup(
    name="qsafenet",
    version="1.0.0",
    description="Quantum Self-Attention Flow Encoder Network for cross-dataset intrusion detection",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Richa Verma, Ravindra Bhat",
    author_email="richaverma107@juit.ac.in",
    url="https://github.com/<author-username>/QSAFE-Net",
    license="MIT",
    packages=find_packages(exclude=["tests", "tests.*", "scripts", "scripts.*"]),
    python_requires=">=3.10",
    install_requires=[
        "torch>=2.4",
        "numpy>=1.24,<2.0",
        "scipy>=1.11",
        "pennylane>=0.39",
        "POT>=0.9.4",
        "PyYAML>=6.0",
        "pandas>=2.1",
        "scikit-learn>=1.4",
        "tqdm>=4.66",
    ],
    extras_require={
        "spark":    ["pyspark==3.5.0", "pyarrow>=15.0"],
        "quantum":  ["qiskit==1.2.0", "qiskit-ibm-runtime==0.27.0", "qiskit-aer==0.15.0"],
        "dev":      ["pytest>=8.0", "pytest-cov>=5.0"],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
)
