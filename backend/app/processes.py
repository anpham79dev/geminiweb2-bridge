"""Shared settings for child processes."""

import subprocess

# Keeps Windows from flashing a console window
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
