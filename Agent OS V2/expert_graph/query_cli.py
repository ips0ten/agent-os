"""Local, read-only JSON CLI for query_expert_graph v1.0."""

import argparse
import json
import sqlite3
import sys
from pathlib import Path

from jsonschema import ValidationError

from .retrieval import Retriever


def run(retriever, source, destination):
    try:
        arguments = json.load(source)
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        print(f"JSON input error: {error}", file=sys.stderr)
        return 2
    if not isinstance(arguments, dict):
        print("Input must be a JSON object", file=sys.stderr)
        return 2
    try:
        output, _ = retriever.search(arguments)
    except ValidationError:
        print("Input does not match query_expert_graph v1.0", file=sys.stderr)
        return 2
    except (OSError, RuntimeError, sqlite3.Error) as error:
        print(f"Unable to access evidence index: {error}", file=sys.stderr)
        return 1
    destination.write(json.dumps(output, ensure_ascii=False, separators=(",", ":")) + "\n")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Read-only expert graph query CLI")
    parser.add_argument("--db", required=True, type=Path, help="Existing SQLite index")
    parser.add_argument("--model-dir", type=Path)
    parser.add_argument("--workspace-profile")
    args = parser.parse_args(argv)
    try:
        retriever = Retriever(args.db, args.model_dir, args.workspace_profile)
        return run(retriever, sys.stdin, sys.stdout)
    except (OSError, RuntimeError, sqlite3.Error) as error:
        print(f"Unable to initialize read-only expert graph query: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
