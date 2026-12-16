"""Markdown rendering of a cost diff, suitable for a PR comment."""

from __future__ import annotations

from .diff import DiffResult


def _money(value: float) -> str:
    return f"${value:,.2f}"


def _signed(value: float) -> str:
    if value >= 0:
        return f"+${value:,.2f}"
    return f"-${abs(value):,.2f}"


def render_markdown(result: DiffResult, *, heading: str = "Monthly cost diff") -> str:
    """Render a :class:`DiffResult` as a Markdown fragment.

    The output contains a per-resource table, the estimated total monthly
    change, and an explicit list of unpriced resources (if any). It is
    plain Markdown suitable for a pull request comment.

    Args:
        result: The cost diff to render.
        heading: Section heading placed above the table.

    Returns:
        The Markdown document, ending with a newline.
    """
    lines: list[str] = [f"## {heading}", ""]
    if not result.rows and not result.unpriced:
        lines.append("No cost-relevant changes.")
        return "\n".join(lines) + "\n"
    lines.append("| Resource | Action | Before | After | Change |")
    lines.append("| --- | --- | --- | --- | --- |")
    for row in result.rows:
        before = _money(row.before) if row.before is not None else "\u2014"
        after = _money(row.after) if row.after is not None else "\u2014"
        lines.append(
            f"| `{row.address}` | {row.action.value} | {before} | {after} | {_signed(row.delta)} |"
        )
    lines.append("")
    if result.rows:
        lines.append(f"**Estimated monthly change: {_signed(result.total)}**")
        lines.append("")
    if result.unpriced:
        lines.append("Unpriced resources (no price entry):")
        lines.append("")
        for address, action in result.unpriced:
            lines.append(f"- `{address}` ({action.value})")
    return "\n".join(lines) + "\n"
