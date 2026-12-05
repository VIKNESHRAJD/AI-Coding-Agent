
import unicodedata

from rich.console import Console
from rich.text import Text

from core.config import Config
from agents.planner import PlannerAgent
from core.generation_engine import GenerationEngine


console = Console()


def normalize_input(value):

    value = unicodedata.normalize("NFKC", value)

    value = "".join(
        char for char in value
        if unicodedata.category(char) != "Cf"
    )

    return value.strip().casefold()


def confirm_generation():

    while True:

        answer = normalize_input(
            input("Generate these files? (y/yes/n/no): ")
        )

        if answer in {"y", "yes"}:
            return True

        if answer in {"n", "no", ""}:
            return False

        console.print(
            "[yellow]Please enter y, yes, n or no.[/]"
        )


def main():

    planner = PlannerAgent()
    engine = GenerationEngine()

    console.print(
        f"AI Coding Agent v{Config.VERSION}",
        style="bold cyan"
    )

    console.print(
        f"Model: {Config.MODEL}"
    )

    while True:

        try:

            task = console.input(
                "\n[bold green]Coding task (or exit): [/]"
            ).strip()

            if normalize_input(task) in {
                "exit", "quit"
            }:
                break

            if not task:
                continue

            with console.status(
                "Creating project plan..."
            ):

                plan = planner.create_plan(task)

            console.print(
                Text(plan.model_dump_json(indent=2))
            )

            if not confirm_generation():

                console.print(
                    "[yellow]Generation cancelled.[/]"
                )

                continue

            with console.status(
                "Generating and validating source files..."
            ):

                workspace = engine.generate(plan)

            console.print(
                Text(
                    f"\nProject saved: {workspace}",
                    style="green"
                )
            )

            console.print(
                "[green]Syntax validation passed.[/]"
            )

            console.print(
                "[yellow]Not executed or "
                "functionally tested.[/]"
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
