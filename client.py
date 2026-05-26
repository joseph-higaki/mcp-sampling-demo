import asyncio
from anthropic import AsyncAnthropic
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.session import RequestContext
from mcp.types import (
    CreateMessageRequestParams,
    CreateMessageResult,
    LoggingMessageNotificationParams,
    TextContent,
    SamplingMessage,
)

anthropic_client = AsyncAnthropic()
model = "claude-sonnet-4-5"

server_params = StdioServerParameters(
    command="uv",
    args=["run", "server.py"],
)


# --- Sampling: server asks the client to call an LLM on its behalf ---

async def chat(input_messages: list[SamplingMessage], max_tokens=4000):
    messages = []
    for msg in input_messages:
        if msg.role == "user" and msg.content.type == "text":
            content = (
                msg.content.text
                if hasattr(msg.content, "text")
                else str(msg.content)
            )
            messages.append({"role": "user", "content": content})
        elif msg.role == "assistant" and msg.content.type == "text":
            content = (
                msg.content.text
                if hasattr(msg.content, "text")
                else str(msg.content)
            )
            messages.append({"role": "assistant", "content": content})

    response = await anthropic_client.messages.create(
        model=model,
        messages=messages,
        max_tokens=max_tokens,
    )

    text = "".join([p.text for p in response.content if p.type == "text"])
    return text


async def sampling_callback(
    context: RequestContext, params: CreateMessageRequestParams
):
    text = await chat(params.messages)
    return CreateMessageResult(
        role="assistant",
        model=model,
        content=TextContent(type="text", text=text),
    )


# --- Logging: server-side ctx.info / ctx.warning messages ---

async def logging_callback(params: LoggingMessageNotificationParams):
    print(f"[log/{params.level}] {params.data}")


# --- Progress: server-side ctx.report_progress notifications ---

async def progress_callback(
    progress: float, total: float | None, message: str | None
):
    if total is not None:
        percentage = (progress / total) * 100
        print(f"[progress] {progress}/{total} ({percentage:.1f}%)")
    else:
        print(f"[progress] {progress}")


# --- Tool runners ---

async def run_summarize(session: ClientSession):
    """Uses sampling: server asks us to run an LLM call."""
    result = await session.call_tool(
        name="summarize",
        arguments={"text_to_summarize": "lots of text"},
    )
    print("Result:", result.content)


async def run_research(session: ClientSession):
    """Uses logging + progress notifications from the server."""
    result = await session.call_tool(
        name="research",
        arguments={"topic": "octopuses"},
        progress_callback=progress_callback,
    )
    print("Result:", result.content)


TOOLS = {
    "1": ("summarize", run_summarize),
    "2": ("research", run_research),
}


def prompt_user() -> str:
    print("Which tool would you like to call?")
    for key, (name, _) in TOOLS.items():
        print(f"  {key}) {name}")
    while True:
        choice = input("Enter choice: ").strip()
        if choice in TOOLS:
            return choice
        print("Invalid choice, try again.")


async def run():
    choice = prompt_user()
    tool_name, runner = TOOLS[choice]
    print(f"\nRunning '{tool_name}'...\n")

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(
            read,
            write,
            sampling_callback=sampling_callback,
            logging_callback=logging_callback,
        ) as session:
            await session.initialize()
            await runner(session)


if __name__ == "__main__":
    asyncio.run(run())
