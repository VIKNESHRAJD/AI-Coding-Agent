
from core.llm_engine import LLMEngine
from rich.console import Console
from rich.panel import Panel

console = Console()


def main():

    console.print(
        Panel.fit(
            "AI Coding Agent v0.1.0",
            style="bold cyan"
        )
    )

    agent = LLMEngine()

    while True:

        task = console.input(
            "\n[bold green]Enter your coding task: [/]"
        ).strip()

        if task.lower() in {"exit", "quit"}:
            break

        if not task:
            continue

        prompt = f"""
You are an expert software engineer.

Generate correct and readable Python code
for the following task.

Task:
{task}

Include a short explanation.
"""

        try:
            with console.status("Generating code..."):
                result = agent.generate(prompt)

            console.print(
                Panel(result, title="AI Response")
            )

        except RuntimeError as error:
            console.print(f"[red]{error}[/]")


if __name__ == "__main__":
    main()
