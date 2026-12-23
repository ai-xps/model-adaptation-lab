#!/usr/bin/env python3
"""Regenerate the synthetic dataset and manifest."""

import argparse

from model_adaptation_lab.cli import cmd_generate

if __name__ == "__main__":
    raise SystemExit(cmd_generate(argparse.Namespace()))
