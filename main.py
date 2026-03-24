#!/usr/bin/env python3
"""
CLI entry point for YouTube Growth Analyzer.
Usage:
  python main.py "https://www.youtube.com/@ChannelHandle"
  python main.py "UCxxxxxxxxxxxxxxxxxxxxxxxxx"
"""
import sys
from orchestrator import run_and_report
from config import YOUTUBE_API_KEY


def main():
    if not YOUTUBE_API_KEY:
        print("Error: Set YOUTUBE_API_KEY in .env (see .env.example)")
        sys.exit(1)
    if len(sys.argv) < 2:
        print("Usage: python main.py <youtube_channel_url_or_id>")
        print("Example: python main.py 'https://www.youtube.com/@MrBeast'")
        sys.exit(1)
    channel_input = sys.argv[1].strip()
    print("Analyzing channel...")
    report = run_and_report(channel_input, output_format="markdown")
    print(report)


if __name__ == "__main__":
    main()
