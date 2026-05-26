import asyncio

from mcp.server.fastmcp import FastMCP, Context
from mcp.types import SamplingMessage, TextContent
from pydantic import Field

mcp = FastMCP(name="Demo Server")


async def do_research(topic: str) -> list[str]:
    await asyncio.sleep(0.5)
    return [
        f"https://example.com/{topic}/intro",
        f"https://example.com/{topic}/deep-dive",
        f"https://example.com/{topic}/references",
    ]


async def generate_report(sources: list[str]) -> str:
    await asyncio.sleep(0.5)
    bullets = "\n".join(f"- {s}" for s in sources)
    return f"Report based on the following sources:\n{bullets}"


@mcp.tool()
async def summarize(text_to_summarize: str, ctx: Context):
    prompt = f"""
        Please summarize the following text:
        {text_to_summarize}
    """

    result = await ctx.session.create_message(
        messages=[
            SamplingMessage(
                role="user", content=TextContent(type="text", text=prompt)
            )
        ],
        max_tokens=4000,
        system_prompt="You are a helpful research assistant.",
    )

    if result.content.type == "text":
        return result.content.text
    else:
        raise ValueError("Sampling failed")


@mcp.tool(
    name="research",
    description="Research a given topic"
)
async def research(
    topic: str = Field(description="Topic to research"),
    *,
    context: Context
):
    await context.info("About to do research...")
    await context.report_progress(20, 100)
    sources = await do_research(topic)
    await asyncio.sleep(2)    
    await context.report_progress(40, 100)
    await asyncio.sleep(2)    
    await context.info("Writing report...")
    await context.report_progress(70, 100)
    results = await generate_report(sources)
    
    return results

if __name__ == "__main__":
    mcp.run(transport="stdio")
