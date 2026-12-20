"""Local operator enrollment CLI. Store the printed token securely."""
import argparse
from services.backend.identity import enroll, revoke

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=["enroll", "revoke"])
    parser.add_argument("database")
    parser.add_argument("device_id")
    args = parser.parse_args()
    if args.operation == "enroll":
        print(enroll(args.database, args.device_id))
    else:
        revoke(args.database, args.device_id)

if __name__ == "__main__":
    main()
