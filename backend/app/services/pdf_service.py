"""
PDF Report Service — generates a styled PDF summary for a code analysis report.
Uses fpdf2 (pure-Python, no external dependencies).
"""
from __future__ import annotations
from typing import TYPE_CHECKING

from fpdf import FPDF


# ── Colour palette ──────────────────────────────────────────────────────────
DARK_BG    = (22,  31,  46)
PANEL_BG   = (27,  37,  54)
ACCENT     = (59, 130, 246)   # blue-500
OK_GREEN   = (52, 211, 153)
WARN_AMBER = (245,158, 11)
CRIT_RED   = (239, 68, 68)
TEXT_LIGHT = (226, 232, 240)
TEXT_MUTED = (100, 116, 139)

SEV_COLORS = {
    "critical": CRIT_RED,
    "high":     WARN_AMBER,
    "medium":   (234,179,8),
    "low":      (148,163,184),
}


class ReportPDF(FPDF):
    def header(self):
        # dark bar at the top
        self.set_fill_color(*DARK_BG)
        self.rect(0, 0, 210, 20, "F")
        self.set_y(5)
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(*TEXT_LIGHT)
        self.cell(0, 10, "CodeGuard  |  Multi-Agent Code Analysis Report", align="C")
        self.ln(14)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*TEXT_MUTED)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")

    # ── helper painters ────────────────────────────────────────────────────
    def _section_title(self, title: str):
        self.ln(4)
        self.set_fill_color(*PANEL_BG)
        self.set_text_color(*ACCENT)
        self.set_font("Helvetica", "B", 11)
        self.cell(0, 8, f"  {title}", ln=True, fill=True)
        self.ln(2)

    def _kv_row(self, key: str, value: str):
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(*TEXT_MUTED)
        self.cell(50, 6, key)
        self.set_font("Helvetica", "", 9)
        self.set_text_color(*TEXT_LIGHT)
        self.multi_cell(0, 6, value)

    def _sev_badge(self, severity: str) -> tuple[int, int, int]:
        return SEV_COLORS.get(severity.lower(), TEXT_MUTED)

    def _issue_row(self, issue: dict):
        sev   = issue.get("severity", "low")
        msg   = issue.get("message", "")
        line  = issue.get("line", "–")
        color = self._sev_badge(sev)

        # badge
        self.set_fill_color(*color)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 7)
        self.cell(22, 5, sev.upper(), fill=True, align="C")

        # line number
        self.set_text_color(*TEXT_MUTED)
        self.set_font("Helvetica", "", 8)
        self.cell(18, 5, f"Line {line}")

        # message
        self.set_text_color(*TEXT_LIGHT)
        self.multi_cell(0, 5, msg)


def generate_report_pdf(
    report_id: int,
    job_id: str,
    final_score: float,
    severity_breakdown: dict,
    summary: str | None,
    agent_results: list[dict],
    created_at: str | None,
) -> bytes:
    """
    Build the PDF and return raw bytes.

    agent_results is a list of dicts:
        { "agent": str, "issues": [...], "summary": {...} }
    """
    pdf = ReportPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # ── Page background ────────────────────────────────────────────────────
    pdf.set_fill_color(*DARK_BG)
    pdf.rect(0, 0, 210, 297, "F")

    # ── Score hero block ───────────────────────────────────────────────────
    score_color = OK_GREEN if final_score >= 7 else (WARN_AMBER if final_score >= 4 else CRIT_RED)
    pdf.set_fill_color(*score_color)
    pdf.rect(10, 22, 40, 24, "F")
    pdf.set_xy(10, 22)
    pdf.set_font("Helvetica", "B", 26)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(40, 24, f"{final_score:.1f}", align="C")

    pdf.set_xy(55, 24)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(*TEXT_LIGHT)
    pdf.cell(0, 8, f"Report #{report_id}")
    pdf.set_xy(55, 32)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*TEXT_MUTED)
    pdf.cell(0, 6, f"Job: {job_id[:24]}...   |   {created_at or 'N/A'}")
    pdf.ln(20)

    # ── Summary ────────────────────────────────────────────────────────────
    if summary:
        pdf._section_title("Summary")
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(*TEXT_LIGHT)
        pdf.multi_cell(0, 6, summary)
        pdf.ln(2)

    # ── Severity table ─────────────────────────────────────────────────────
    pdf._section_title("Severity Breakdown")
    col_w = 44
    headers = ["Critical", "High", "Medium", "Low"]
    sev_keys = ["critical", "high", "medium", "low"]
    colors   = [CRIT_RED, WARN_AMBER, (234,179,8), (148,163,184)]

    for h, c in zip(headers, colors):
        pdf.set_fill_color(*c)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(col_w, 8, h, fill=True, align="C")
    pdf.ln()
    for k in sev_keys:
        pdf.set_fill_color(*PANEL_BG)
        pdf.set_text_color(*TEXT_LIGHT)
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(col_w, 12, str(severity_breakdown.get(k, 0)), fill=True, align="C")
    pdf.ln(14)

    # ── Per-agent sections ─────────────────────────────────────────────────
    agent_colors = {
        "syntax":      (99,102,241),
        "logic":       (139,92,246),
        "performance": (245,158,11),
        "security":    (239,68,68),
    }

    for ar in agent_results:
        agent_name = ar.get("agent", "unknown")
        issues     = ar.get("issues", [])
        ag_color   = agent_colors.get(agent_name.lower(), ACCENT)

        pdf._section_title(f"{agent_name.capitalize()} Agent — {len(issues)} issue(s)")

        if not issues:
            pdf.set_font("Helvetica", "I", 9)
            pdf.set_text_color(*TEXT_MUTED)
            pdf.cell(0, 6, "  No issues found.", ln=True)
        else:
            for issue in issues:
                pdf._issue_row(issue)
        pdf.ln(2)

    return bytes(pdf.output())
