"""Reporting and web UI rendering subpackage."""

from src.reporting.report_writer import save_reports
from src.reporting.web_views import render_dashboard

__all__ = ["render_dashboard", "save_reports"]
