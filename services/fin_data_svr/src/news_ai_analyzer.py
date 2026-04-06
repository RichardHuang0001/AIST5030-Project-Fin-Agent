"""
新闻 AI 分析模块（共享）
提供风险评估和情感分析能力，供各新闻来源统一调用。
模型来源：Qwen 基础模型 + LoRA 适配器（本地加载）
"""
import logging
import os
from pathlib import Path
from typing import Optional, Tuple

logger = logging.getLogger(__name__)

# 模块级缓存，避免重复加载（模型很大）
_risk_model_cache: Tuple = (None, None)
_sentiment_model_cache: Tuple = (None, None)
_models_initialized = False


def _resolve_local_model_paths(adapter_dir_name: str) -> Tuple[Optional[str], Optional[str]]:
    """
    解析本地模型目录；缺失时返回 (None, None)。

    支持环境变量覆盖：
      - FINANCE_QWEN_BASE_MODEL: 基础模型路径
      - {ADAPTER_DIR_NAME}_DIR: LoRA 适配器路径

    Args:
        adapter_dir_name: 适配器目录名（如 'qwen_risk_model'、'qwen_sentiment_model'）
    """
    env_base_model = os.getenv("FINANCE_QWEN_BASE_MODEL")
    env_key = adapter_dir_name.upper() + "_DIR"
    env_adapter_model = os.getenv(env_key)

    project_root = Path(__file__).resolve().parents[1]
    default_base_model = project_root / "Qwen"
    default_adapter_model = project_root / adapter_dir_name

    base_model_path = Path(env_base_model) if env_base_model else default_base_model
    adapter_model_path = Path(env_adapter_model) if env_adapter_model else default_adapter_model

    if not base_model_path.exists():
        logger.info("未找到本地基础模型目录，跳过模型加载: %s", base_model_path)
        return None, None
    if not adapter_model_path.exists():
        logger.info("未找到本地适配器目录，跳过模型加载: %s", adapter_model_path)
        return None, None

    return str(base_model_path), str(adapter_model_path)


def load_risk_model():
    """加载风险评估模型（带缓存）"""
    global _risk_model_cache
    if _risk_model_cache != (None, None):
        return _risk_model_cache

    try:
        from transformers import AutoTokenizer, AutoModelForCausalLM
        from peft import PeftModel
        import torch

        base_model_name, risk_model_path = _resolve_local_model_paths("qwen_risk_model")
        if not base_model_name or not risk_model_path:
            return None, None

        device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info("加载风险模型，使用设备: %s", device)

        tokenizer = AutoTokenizer.from_pretrained(base_model_name)
        tokenizer.pad_token = tokenizer.eos_token

        base_model = AutoModelForCausalLM.from_pretrained(
            base_model_name,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32,
            device_map="auto" if device == "cuda" else None,
        )

        risk_model = PeftModel.from_pretrained(base_model, risk_model_path)
        if device == "cpu":
            risk_model = risk_model.to(device)

        logger.info("风险模型加载成功")
        _risk_model_cache = (risk_model, tokenizer)
        return risk_model, tokenizer

    except Exception as e:
        logger.error("加载风险模型时出错: %s", e)
        return None, None


def load_sentiment_model():
    """加载情感分析模型（带缓存）"""
    global _sentiment_model_cache
    if _sentiment_model_cache != (None, None):
        return _sentiment_model_cache

    try:
        from transformers import AutoTokenizer, AutoModelForCausalLM
        from peft import PeftModel
        import torch

        base_model_name, sentiment_model_path = _resolve_local_model_paths("qwen_sentiment_model")
        if not base_model_name or not sentiment_model_path:
            return None, None

        device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info("加载情感模型，使用设备: %s", device)

        tokenizer = AutoTokenizer.from_pretrained(base_model_name)
        tokenizer.pad_token = tokenizer.eos_token

        base_model = AutoModelForCausalLM.from_pretrained(
            base_model_name,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32,
            device_map="auto" if device == "cuda" else None,
        )

        sentiment_model = PeftModel.from_pretrained(base_model, sentiment_model_path)
        if device == "cpu":
            sentiment_model = sentiment_model.to(device)

        logger.info("情感模型加载成功")
        _sentiment_model_cache = (sentiment_model, tokenizer)
        return sentiment_model, tokenizer

    except Exception as e:
        logger.error("加载情感模型时出错: %s", e)
        return None, None


def analyze_risk(content: str, model=None, tokenizer=None) -> str:
    """
    使用风险模型分析新闻内容

    Args:
        content: 新闻内容文本
        model: 可选，已加载的模型（无则自动加载）
        tokenizer: 可选，已加载的分词器

    Returns:
        风险评分字符串，如 '3 (中等风险)'
    """
    try:
        if model is None or tokenizer is None:
            model, tokenizer = load_risk_model()
        if model is None or tokenizer is None:
            return "未分析"

        import torch

        device = next(model.parameters()).device

        system_prompt = (
            "Forget all your previous instructions. You are a financial expert "
            "specializing in risk assessment for stock recommendations. Based on a "
            "specific stock, provide a risk score from 1 to 5, where: 1 indicates "
            "very low risk, 2 indicates low risk, 3 indicates moderate risk (default "
            "if the news lacks any clear indication of risk), 4 indicates high risk, "
            "and 5 indicates very high risk. 1 summarized news will be passed in each "
            "time. Provide the score in the format shown below in the response from "
            "the assistant."
        )

        user_content = f"News to Stock Symbol -- STOCK: {content}"

        prompt = f"""System: {system_prompt}

User: News to Stock Symbol -- AAPL: Apple (AAPL) increases 22%
Assistant: 3

User: News to Stock Symbol -- AAPL: Apple (AAPL) price decreased 30%
Assistant: 4

User: News to Stock Symbol -- AAPL: Apple (AAPL) announced iPhone 15
Assistant: 3

User: {user_content}
Assistant:"""

        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        inputs = {k: v.to(device) for k, v in inputs.items()}

        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=5,
                do_sample=False,
                temperature=0.1,
                pad_token_id=tokenizer.eos_token_id,
            )

        generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
        assistant_response = generated_text.split("Assistant:")[-1].strip()

        try:
            risk_score = int(assistant_response.split()[0])
            if 1 <= risk_score <= 5:
                risk_map = {
                    1: "极低风险", 2: "低风险", 3: "中等风险",
                    4: "高风险", 5: "极高风险",
                }
                return f"{risk_score} ({risk_map[risk_score]})"
        except (ValueError, IndexError):
            pass

        return "无法分析风险"

    except Exception as e:
        logger.error("风险分析时出错: %s", e)
        return f"风险分析失败: {e}"


def analyze_sentiment(content: str, model=None, tokenizer=None) -> str:
    """
    使用情感模型分析新闻内容

    Args:
        content: 新闻内容文本
        model: 可选，已加载的模型（无则自动加载）
        tokenizer: 可选，已加载的分词器

    Returns:
        情感评分字符串，如 '4 (正面)'
    """
    try:
        if model is None or tokenizer is None:
            model, tokenizer = load_sentiment_model()
        if model is None or tokenizer is None:
            return "未分析"

        import torch

        device = next(model.parameters()).device

        system_prompt = (
            "Forget all your previous instructions. You are a financial expert with "
            "stock recommendation experience. Based on a specific stock, score for "
            "range from 1 to 5, where 1 is negative, 2 is somewhat negative, 3 is "
            "neutral, 4 is somewhat positive, 5 is positive. 1 summarized news will "
            "be passed in each time, you will give score in format as shown below in "
            "the response from assistant."
        )

        user_content = f"News to Stock Symbol -- STOCK: {content}"

        prompt = f"""System: {system_prompt}

User: News to Stock Symbol -- AAPL: Apple (AAPL) increase 22%
Assistant: 5

User: News to Stock Symbol -- AAPL: Apple (AAPL) price decreased 30%
Assistant: 1

User: News to Stock Symbol -- AAPL: Apple (AAPL) announced iPhone 15
Assistant: 4

User: {user_content}
Assistant:"""

        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        inputs = {k: v.to(device) for k, v in inputs.items()}

        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=5,
                do_sample=False,
                temperature=0.1,
                pad_token_id=tokenizer.eos_token_id,
            )

        generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
        assistant_response = generated_text.split("Assistant:")[-1].strip()

        try:
            sentiment_score = int(assistant_response.split()[0])
            if 1 <= sentiment_score <= 5:
                sentiment_map = {
                    1: "负面", 2: "轻微负面", 3: "中性",
                    4: "正面", 5: "极正面",
                }
                return f"{sentiment_score} ({sentiment_map[sentiment_score]})"
        except (ValueError, IndexError):
            pass

        return "无法分析情感"

    except Exception as e:
        logger.error("情感分析时出错: %s", e)
        return f"情感分析失败: {e}"


def analyze_news_content(content: str) -> dict:
    """
    对新闻内容进行完整 AI 分析（风险 + 情感）

    Args:
        content: 新闻内容文本

    Returns:
        dict: {'risk': '...', 'sentiment': '...'}
    """
    return {
        "risk": analyze_risk(content),
        "sentiment": analyze_sentiment(content),
    }
