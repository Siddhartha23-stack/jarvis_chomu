"""Local operator session management."""
import argparse
import getpass
from services.backend import sessions

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=["issue", "revoke"])
    parser.add_argument("database")
    parser.add_argument("--actor")
    args = parser.parse_args()
    if args.operation == "issue":
        print(sessions.issue(args.database, args.actor))
    else:
        sessions.revoke(args.database, getpass.getpass("Session token: "))

if __name__ == "__main__":
    main()
