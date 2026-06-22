import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import typer
from rich.console import Console
from rich.prompt import Prompt
from rich.markdown import Markdown

from .ingest import ingest_all
from .retrieve import retrieve, format_context
from .agent import run_agent
from .llm import chat_stream

app = typer.Typer()
console = Console()


@app.command()
def ingest(data_dir: str = "data"):
    """导入文档到向量库"""
    ingest_all(data_dir)


@app.command()
def ask(query: str):
    """基于知识库回答一个问题"""
    docs = retrieve(query)
    if not docs:
        console.print("[yellow]未检索到相关内容，直接询问模型...[/yellow]")
        context = ""
    else:
        context = format_context(docs)
        console.print(f"[green]检索到 {len(docs)} 个相关片段[/green]")

    answer = run_agent(query, context=context)
    console.print(Markdown(answer))


@app.command()
def chat():
    """交互式对话模式（自动检索 + Agent）"""
    console.print("[bold]DeepRAGent Chat[/bold] (输入 /exit 退出, /ingest 重新导入)")
    while True:
        query = Prompt.ask("[bold blue]You[/bold blue]")
        if query.lower() in ("/exit", "/quit"):
            break
        if query.lower() == "/ingest":
            ingest_all()
            continue

        docs = retrieve(query)
        context = format_context(docs) if docs else ""
        if docs:
            console.print(f"[dim]检索到 {len(docs)} 个相关片段[/dim]")

        messages = [
            {"role": "system", "content": "你是一个基于知识库的智能助手。根据检索到的内容回答用户问题，如果检索内容不够，结合你的知识回答。"},
        ]
        if context:
            messages.append({
                "role": "system",
                "content": f"检索到的参考内容：\n{context}",
            })
        messages.append({"role": "user", "content": query})

        console.print("[bold green]Assistant[/bold green]")
        full = ""
        for chunk in chat_stream(messages):
            full += chunk
            console.print(chunk, end="")
        console.print()


if __name__ == "__main__":
    app()
