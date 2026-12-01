"""Presentation helpers: pure functions that turn tasks and times into text for the screen.

Nothing here reads input or prints. The functions return strings and ``cli`` does
the printing, which keeps the wording easy to test on its own. This layer may use
the domain but nothing else of ours (an architecture test checks that). Its modules:
``table`` (the task table and times), ``results`` (the line a command prints for its
result) and ``hints`` (advice, warnings and refusals).
"""
