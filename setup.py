from setuptools import setup, find_packages

setup(
    name="qgrader",
    version="0.1.0",
    description="Grader para ejercicios de computación cuántica del Entrenador AER",
    author="Miguel Alfonso Martinez",
    packages=find_packages(),
    install_requires=[
        "numpy",
        "requests"
    ],
    python_requires=">=3.8",
)
