from setuptools import setup

setup(
    name="llmguard-ai",
    version="1.7.0",
    package_dir={"llmguard": "backend/llmguard", "sdk": "sdk"},
    packages=["llmguard", "sdk"],
    install_requires=["scikit-learn>=1.3,<2", "numpy>=1.24,<3"],
)

