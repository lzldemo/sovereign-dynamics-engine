"""
Agent 工厂模块
==============
提供统一的大语言模型实例化接口。
双工厂模式：
- create_llm(): LangChain ChatOpenAI，用于自由文本输出 (Probe, RedTeam, Anomaly, Chief)
- create_instructor_client(): instructor AsyncInstructor，用于强制结构化输出 (Quant, Institution)
"""
from langchain_openai import ChatOpenAI
from instructor import from_openai
from openai import AsyncOpenAI
import instructor

from src.config import settings


def create_llm() -> ChatOpenAI:
    """
    创建 LangChain ChatOpenAI 实例（用于自由文本输出）。
    适用 Agent: Probe, RedTeam, Anomaly, Chief

    Returns:
        ChatOpenAI: 配置好的 LangChain LLM 实例
    """
    return ChatOpenAI(
        model=settings.model_name,
        api_key=settings.openai_api_key,
        base_url=settings.api_base_url,
        temperature=0.1,
    )


def create_instructor_client() -> instructor.AsyncInstructor:
    """
    创建 instructor 补丁的 AsyncOpenAI 客户端（用于强制结构化输出）。
    适用 Agent: Quant, Institution

    instructor 通过 TOOLS 模式强制 LLM 输出符合 Pydantic schema，
    内置自动重试机制，消除 JSON 解析的脆弱性。

    Returns:
        instructor.AsyncInstructor: 配置好的 instructor 客户端
    """
    client = AsyncOpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.api_base_url,
    )
    return from_openai(client, mode=instructor.Mode.TOOLS)
