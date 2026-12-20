"""Run explicitly selected read-only connectors."""
import argparse
import json
from packages.connectors.applications import discover
from packages.connectors.development import git_status
from packages.connectors.documents import inspect_document
from packages.connectors.files import file_metadata
from packages.connectors.browser import research

def main():
    parser = argparse.ArgumentParser()
    subs = parser.add_subparsers(dest="command", required=True)
    subs.add_parser("discover")
    git = subs.add_parser("git-status")
    git.add_argument("root")
    for name in ("document", "file"):
        p = subs.add_parser(name)
        p.add_argument("root")
        p.add_argument("relative")
    web = subs.add_parser("research")
    web.add_argument("url")
    args = parser.parse_args()
    if args.command == "discover":
        result = discover()
    elif args.command == "git-status":
        result = git_status(args.root)
    elif args.command == "document":
        result = inspect_document(args.root, args.relative)
    elif args.command == "file":
        result = file_metadata(args.root, args.relative)
    else:
        result = research(args.url)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
