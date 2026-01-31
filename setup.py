from setuptools import setup, find_packages

setup(
    name="enhanced_iona_bot",
    version="0.1.0",
    packages=find_packages(),  # This detects enhanced_iona_bot automatically
    include_package_data=True,
    install_requires=[
        "transformers>=4.41.0",
        "datasets>=2.19.0",
        "torch>=2.2.0",
        "accelerate>=0.29.0",
        "python-dateutil",
        "pytz",
    ],
    entry_points={
        'console_scripts': [
            'iona-bot = enhanced_iona_bot.enhanced_chatbot:main',
        ],
    },
)
