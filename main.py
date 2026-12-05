
import time

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from core.config import Config
from agents.planner import PlannerAgent


console = Console()


def display_plan(plan):

    console.print(
        Panel(
            Text(plan.description),
            title=Text(plan.project_name),
            border_style="cyan"
        )
    )

    table = Table(
        title="Project Overview"
    )

    table.add_column("Property")
    table.add_column("Details")

    table.add_row(
        "Language",
        Text(plan.language)
    )

    table.add_row(
        "Complexity",
        Text(plan.complexity)
    )

    table.add_row(
        "Dependencies",
        Text(
            ", ".join(plan.dependencies)
            or "None"
        )
    )

    table.add_row(
        "Entry Point",
        Text(plan.entry_point)
    )

    console.print(table)

    console.print(
        "\n[bold cyan]Implementation Steps[/]"
    )

    for index, step in enumerate(
        plan.steps, start=1
    ):

        console.print(
            Text(f"{index}. {step}")
        )

    files = Table(
        title="Required Files"
    )

    files.add_column("File")
    files.add_column("Purpose")

    for file in plan.files:

        files.add_row(
            Text(file.path),
            Text(file.purpose)
        )

    console.print(files)

    console.print(
        "\n[bold yellow]Testing Strategy[/]"
    )

    for test in plan.testing_strategy:

        console.print(
            Text(f"• {test}")
        )

    console.print(
        Panel(
            Text(plan.expected_output),
            title="Expected Output",
            border_style="green"
        )
    )


def main():

    console.print(
        Panel.fit(
            f"{Config.AGENT_NAME} v{Config.VERSION}\n"
            f"Model: {Config.MODEL}\n"
            "Phase 2: Intelligence Engine",
            style="bold cyan"
        )
    )

    planner = PlannerAgent()

    while True:

        try:

            task = console.input(
                "\n[bold green]Coding task: [/]"
            ).strip()

            if task.lower() in {
                "exit", "quit"
            }:
                break

            if task.lower() == "clear":

                planner.clear_history()

                console.print(
                    "[green]History cleared.[/]"
                )

                continue

            if not task:
                continue

            start = time.perf_counter()

            with console.status(
                "Analyzing requirements "
                "and creating plan..."
            ):

                plan = planner.create_plan(task)

            display_plan(plan)

            duration = (
                time.perf_counter() - start
            )

            console.print(
                f"[green]Plan generated in "
                f"{duration:.2f} seconds.[/]"
            )

        except (KeyboardInterrupt, EOFError):

            console.print("\nExiting agent.")
            break

        except Exception as error:

            console.print(
                Text(
                    f"Error: {error}",
                    style="red"
                )
            )


if __name__ == "__main__":
    main()
