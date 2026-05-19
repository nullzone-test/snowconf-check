"""CLI entry point for snowconf-check."""

import click
import sys
from pathlib import Path

from .validator import validate_config, ConfigError
from .health import check_endpoint_reachability


@click.group()
@click.version_option()
def main():
    """Snowflake connection configuration validator."""
    pass


@main.command()
@click.option("--profile", default=None, help="Specific profile to validate")
@click.option("--format", "output_format", type=click.Choice(["table", "json"]), default="table")
@click.option("--config-path", default=None, help="Override config file path")
def validate(profile, output_format, config_path):
    """Validate connection configuration syntax and fields."""
    config_file = Path(config_path) if config_path else _default_config_path()

    if not config_file.exists():
        click.echo(f"Error: Config file not found: {config_file}", err=True)
        sys.exit(1)

    try:
        results = validate_config(config_file, profile=profile)
        _render_results(results, output_format)
    except ConfigError as e:
        click.echo(f"Validation error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.option("--all-profiles", is_flag=True, help="Check all profiles")
@click.option("--timeout", default=10, help="Connection timeout in seconds")
def health(all_profiles, timeout):
    """Run full health check including connectivity test."""
    config_file = _default_config_path()

    if not config_file.exists():
        click.echo(f"Error: Config file not found: {config_file}", err=True)
        sys.exit(1)

    results = validate_config(config_file)
    for profile_name, profile_result in results.items():
        if profile_result["valid"]:
            reachable = check_endpoint_reachability(
                profile_result["account"], timeout=timeout
            )
            profile_result["reachable"] = reachable

    _render_results(results, "table")


def _default_config_path() -> Path:
    """Get default Snowflake connections.toml path."""
    return Path.home() / ".snowflake" / "connections.toml"


def _render_results(results: dict, output_format: str):
    """Render validation results."""
    if output_format == "json":
        import json
        click.echo(json.dumps(results, indent=2))
    else:
        from rich.console import Console
        from rich.table import Table

        console = Console()
        table = Table(title="Connection Validation Results")
        table.add_column("Profile", style="cyan")
        table.add_column("Status", style="green")
        table.add_column("Issues", style="yellow")

        for name, result in results.items():
            status = "✓ Valid" if result["valid"] else "✗ Invalid"
            issues = ", ".join(result.get("issues", [])) or "None"
            table.add_row(name, status, issues)

        console.print(table)
