import argparse
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

def load_memory(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)

def analyze_conversations(conversations, latest: int):
    total = len(conversations)
    subset = conversations[-latest:] if latest else conversations
    response_counter = Counter()
    short_responses = []
    identity_misses = []
    timestamp_parser = lambda value: datetime.fromisoformat(value) if value else None

    for entry in subset:
        response = entry.get("iona", "").strip()
        response_counter[response] += 1
        if len(response.split()) <= 5:
            short_responses.append(entry)
        if "iona" not in response.lower():
            identity_misses.append(entry)

    repeated = [
        (resp, count)
        for resp, count in response_counter.items()
        if count > 1
    ]
    repeated.sort(key=lambda item: item[1], reverse=True)

    return {
        "total": total,
        "reviewed": len(subset),
        "short": short_responses,
        "identity_misses": identity_misses,
        "repeated": repeated,
        "subset": subset,
        "parse_ts": timestamp_parser,
    }

def format_entry(entry, parse_ts):
    stamp = entry.get("timestamp")
    parsed = None
    if stamp:
        try:
            parsed = parse_ts(stamp)
        except ValueError:
            parsed = None
    stamp_text = parsed.isoformat(timespec="seconds") if parsed else stamp or "unknown"
    human = entry.get("human", "").strip()
    iona = entry.get("iona", "").strip()
    return f"- {stamp_text} | Human: {human} | Iona: {iona}"

def main():
    parser = argparse.ArgumentParser(description="Review Superior Iona memory log.")
    parser.add_argument(
        "--memory",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "superior_iona_memory.json",
        help="Path to superior_iona_memory.json",
    )
    parser.add_argument(
        "--latest",
        type=int,
        default=50,
        help="Number of most recent conversations to inspect (0 for all)",
    )
    args = parser.parse_args()

    if not args.memory.exists():
        raise FileNotFoundError(f"Memory file not found: {args.memory}")

    memory = load_memory(args.memory)
    conversations = memory.get("conversations", [])
    if not conversations:
        print("No stored conversations yet.")
        return

    summary = analyze_conversations(conversations, args.latest)
    parse_ts = summary["parse_ts"]

    print(f"Total conversations stored: {summary['total']}")
    print(f"Conversations reviewed: {summary['reviewed']}")
    print()

    if summary["repeated"]:
        print("Top repeated responses:")
        for response, count in summary["repeated"][:10]:
            print(f"  x{count} -> {response}")
        print()

    if summary["short"]:
        print("Responses with five or fewer words:")
        for entry in summary["short"][:10]:
            print(format_entry(entry, parse_ts))
        print()

    if summary["identity_misses"]:
        print("Responses missing explicit identity cues:")
        for entry in summary["identity_misses"][:10]:
            print(format_entry(entry, parse_ts))
        print()

    print("Sample of reviewed conversations:")
    for entry in summary["subset"][-10:]:
        print(format_entry(entry, parse_ts))

if __name__ == "__main__":
    main()
