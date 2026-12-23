#!/usr/bin/env python3
"""Check architecture, MLX, disk, dataset hashes and model cache."""

import argparse

from model_adaptation_lab.cli import cmd_preflight

if __name__ == "__main__":
    raise SystemExit(cmd_preflight(argparse.Namespace()))
