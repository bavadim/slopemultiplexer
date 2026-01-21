#!/usr/bin/env python3
import argparse
import json
import os
from urllib.parse import urlparse
from telethon import TelegramClient
from telethon.errors import UsernameInvalidError, UsernameNotOccupiedError
from telethon.extensions import markdown


def positive_int(value: str) -> int:
    num = int(value)
    if num <= 0:
        raise argparse.ArgumentTypeError("limit must be a positive integer")
    return num


def parse_args():
    examples = (
        "Examples:\n"
        "  python parse.py @telegram --limit 10\n"
        "  python parse.py telegram --limit 10\n"
        "  python parse.py https://t.me/telegram --limit 10\n"
    )
    parser = argparse.ArgumentParser(
        description="Parse recent messages from a Telegram channel",
        epilog=examples,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "channel",
        help="Channel username (with or without @) or t.me link",
    )
    parser.add_argument(
        "--limit",
        type=positive_int,
        default=100,
        help="Number of most recent messages to fetch (default: 100)",
    )
    return parser.parse_args()


def normalize_channel(raw: str) -> str:
    raw = raw.strip()
    if not raw:
        raise ValueError("Channel is required")

    if raw.startswith("http://") or raw.startswith("https://"):
        parsed = urlparse(raw)
        if parsed.netloc in {"t.me", "www.t.me", "telegram.me", "www.telegram.me"}:
            raw = parsed.path
        else:
            raise ValueError("Only t.me links are supported")
    elif raw.startswith("t.me/"):
        raw = raw[len("t.me/") :]

    if raw.startswith("@"):
        raw = raw[1:]

    raw = raw.split("?", 1)[0].split("#", 1)[0].strip("/")
    if not raw:
        raise ValueError("Channel is required")
    return raw


def env_int(name: str) -> int:
    value = os.environ.get(name, "").strip()
    if not value:
        raise ValueError(f"{name} is not set")
    return int(value)


def message_to_markdown(msg) -> str:
    text = msg.message or ""
    entities = msg.entities or []
    if entities:
        return markdown.unparse(text, entities)
    return text


def main():
    args = parse_args()

    try:
        api_id = env_int("TELEGRAM_API_ID")
        api_hash = os.environ.get("TELEGRAM_API_HASH", "").strip()
        if not api_hash:
            raise ValueError("TELEGRAM_API_HASH is not set")
        channel = normalize_channel(args.channel)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc

    client = TelegramClient("slope", api_id, api_hash)

    async def run():
        try:
            entity = await client.get_entity(channel)
        except (UsernameInvalidError, UsernameNotOccupiedError) as exc:
            raise SystemExit("Channel not found") from exc

        collected = []
        offset_id = 0
        batch_size = max(args.limit, 100)

        while len(collected) < args.limit:
            messages = await client.get_messages(
                entity, limit=batch_size, offset_id=offset_id
            )
            if not messages:
                break

            for msg in messages:
                text = message_to_markdown(msg).strip()
                if not text:
                    continue
                collected.append((msg, text))
                if len(collected) >= args.limit:
                    break

            offset_id = messages[-1].id

        for msg, text in reversed(collected):
            item = {
                "id": msg.id,
                "date": msg.date.isoformat() if msg.date else None,
                "sender_id": getattr(msg.sender_id, "user_id", msg.sender_id),
                "text": text,
                "views": msg.views,
                "forwards": msg.forwards,
                "replies": msg.replies.replies if msg.replies else 0,
            }
            print(json.dumps(item, ensure_ascii=False))

    with client:
        client.loop.run_until_complete(run())


if __name__ == "__main__":
    main()
