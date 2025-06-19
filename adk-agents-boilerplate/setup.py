"""Setup configuration for ADK Agents Boilerplate"""

from setuptools import setup, find_packages

setup(
    name="adk-agents-boilerplate",
    version="0.1.0",
    description="Google ADK Agents Boilerplate with enhanced functionality",
    author="AI Architect Team",
    packages=find_packages(include=['agents', 'agents.*', 'common', 'common.*', 'tools', 'tools.*', 'config']),
    install_requires=[
        "google-adk>=0.1.0",
        "streamlit>=1.29.0",
        "langchain>=0.1.0",
        "langgraph>=0.0.20",
        "dspy-ai>=2.0.0",
        "python-dotenv>=1.0.0",
        "pydantic>=2.0.0",
        "numpy>=1.24.0",
        "aiohttp>=3.9.0",
        "websockets>=12.0",
    ],
    extras_require={
        'rag': [
            'chromadb>=0.4.0',
            'faiss-cpu>=1.7.4',
            'tiktoken>=0.5.0',
        ],
        'database': [
            'psycopg2-binary>=2.9.0',
            'sqlalchemy>=2.0.0',
        ],
        'dev': [
            'pytest>=7.0.0',
            'pytest-asyncio>=0.21.0',
            'black>=23.0.0',
            'flake8>=6.0.0',
        ]
    },
    python_requires=">=3.8",
    entry_points={
        'console_scripts': [
            'adk-chat=apps.chat_ui:main',
            'adk-multi-agent=apps.multi_agent_ui:main',
        ],
    },
)