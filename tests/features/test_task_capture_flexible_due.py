"""Binds the flexible-due-input feature files to the shared step definitions."""

from pytest_bdd import scenarios

scenarios("task_capture_flexible_due.feature", "due_preview.feature")
