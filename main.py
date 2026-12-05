
from rich.console import Console
from rich.text import Text
from agents.planner import PlannerAgent
from core.generation_engine import GenerationEngine

console = Console()


def main():

    planner = PlannerAgent()
    engine = GenerationEngine()

    console.print(
        "AI Coding Agent v0.3.0 — Code Generation",
        style="bold cyan"
    )

    while True:

        try:

            task = console.input(
                "\n[bold green]Coding task (or exit): [/]"
            ).strip()

            if task.lower() in {"exit", "quit"}:
                break

            if not task:
                continue

            with console.status(
                "Creating project plan..."
            ):

                plan = planner.create_plan(
                    task
                    + "\nPlan only Python .py files, "
                    "including tests; at most 12 files. "
                    "List dependencies as package names "
                    "or exact == versions. "
                    "Do not list requirements.txt or "
                    "manifest.json; the engine creates those."
                )

            console.print(
                Text(plan.model_dump_json(indent=2))
            )

            while True:

                confirmation = console.input(
                    "\n[bold yellow]"
                    "Generate these files? (y/yes/n/no): "
                    "[/]"
                ).strip().lower()

                if confirmation in {"y", "yes"}:
                    approved = True
                    break

                if confirmation in {"n", "no", ""}:
                    approved = False
                    break

                console.print(
                    "[yellow]Please enter y, yes, n or no.[/]"
                )

            if not approved:

                console.print(
                    "[yellow]Code generation cancelled.[/]"
                )

                continue

            with console.status(
                "Generating and validating source files..."
            ):

                workspace = engine.generate(plan)

            console.print(
                Text(
                    f"\nProject saved: {workspace}\n"
                    "Syntax checked successfully.\n"
                    "Not executed or functionally tested.",
                    style="green"
                )
            )

        except (KeyboardInterrupt, EOFError):

            console.print("\nExiting AI Coding Agent.")
            break

        except Exception as exc:

            console.print(
                Text(f"Error: {exc}", style="red")
            )


if __name__ == "__main__":
    main()
