"""
Summarize Tool
Generate summaries of text using LLM.
"""

from typing import Dict, Any, Optional

from app.tools.registry import register_tool, ToolParameter


@register_tool(
    name="summarize",
    description="Generate a summary of the provided text. Can create brief, detailed, or custom-length summaries.",
    parameters=[
        ToolParameter(
            name="text",
            type="string",
            description="The text to summarize",
            required=True
        ),
        ToolParameter(
            name="length",
            type="string",
            description="Summary length: 'brief' (2-3 sentences), 'medium' (1 paragraph), or 'detailed' (multiple paragraphs). Default: 'medium'",
            required=False,
            default="medium"
        ),
        ToolParameter(
            name="focus",
            type="string",
            description="Optional focus area or specific aspect to emphasize in the summary",
            required=False
        )
    ],
    category="core"
)
async def summarize_handler(arguments: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Summarize text using LLM
    
    Args:
        arguments: Tool arguments (text, length, focus)
        context: Additional context (bedrock_service)
    
    Returns:
        Dict with summary
    """
    text = arguments.get("text")
    length = arguments.get("length", "medium")
    focus = arguments.get("focus")
    
    if not text:
        raise ValueError("Text is required for summarization")
    
    if not context or "bedrock_service" not in context:
        raise ValueError("Bedrock service required for summarization")
    
    bedrock_service = context["bedrock_service"]
    
    # Build system prompt based on length
    length_instructions = {
        "brief": "Provide a brief summary in 2-3 sentences.",
        "medium": "Provide a concise summary in one paragraph (4-6 sentences).",
        "detailed": "Provide a detailed summary covering all key points, organized in multiple paragraphs."
    }
    
    instruction = length_instructions.get(length, length_instructions["medium"])
    
    # Add focus if specified
    if focus:
        instruction += f" Focus specifically on: {focus}"
    
    system_prompt = f"""You are a summarization expert. {instruction}
    
Be accurate, objective, and preserve important details. Do not add information not present in the original text."""
    
    user_prompt = f"Please summarize the following text:\n\n{text}"
    
    # Call Bedrock for summarization
    try:
        summary = await bedrock_service.generate_text(
            messages=[{"role": "user", "content": user_prompt}],
            system_prompt=system_prompt,
            max_tokens=get_max_tokens_for_length(length)
        )
        
        return {
            "summary": summary,
            "length": length,
            "original_length": len(text),
            "summary_length": len(summary)
        }
    
    except Exception as e:
        raise ValueError(f"Failed to generate summary: {str(e)}")


def get_max_tokens_for_length(length: str) -> int:
    """Get appropriate max tokens based on summary length"""
    token_limits = {
        "brief": 150,
        "medium": 300,
        "detailed": 800
    }
    return token_limits.get(length, 300)
