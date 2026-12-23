from setuptools import setup

setup(
    name="llmguard-ai",
    version="2.0.0rc1",
    package_dir={"llmguard": "backend/llmguard", "sdk": "sdk"},
    packages=["llmguard", "sdk"],
    install_requires=["scikit-learn>=1.3,<2", "numpy>=1.24,<3"],
)

