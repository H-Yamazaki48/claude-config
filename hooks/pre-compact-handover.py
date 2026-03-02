#!/usr/bin/env python3
import json
import sys
import os
from datetime import date

def extract_conversation(jsonl_path):
    messages = []
    try:
        with open(jsonl_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if not isinstance(d, dict):
                    continue
                msg = d.get("message", {})
                if not isinstance(msg, dict):
                    continue
                role = msg.get("role", "")
                if role not in ("user", "assistant"):
                    continue
                content = msg.get("content", [])
                if not isinstance(content, list):
                    continue
                for c in content:
                    if not isinstance(c, dict):
                        continue
                    if c.get("type") == "text" and c.get("text", "").strip():
                        messages.append({"role": role, "text": c["text"].strip()})
    except Exception as e:
        print(f"Error reading JSONL: {e}", file=sys.stderr)
    return messages

def main():
    raw = sys.stdin.read()
    try:
        hook_data = json.loads(raw)
    except json.JSONDecodeError:
        hook_data = {}

    transcript_path = hook_data.get("transcript_path", "")
    cwd = hook_data.get("cwd", os.getcwd())
    trigger = hook_data.get("trigger", "unknown")

    messages = []
    if transcript_path and os.path.exists(transcript_path):
        messages = extract_conversation(transcript_path)
    else:
        print(f"transcript_path not found: {transcript_path}", file=sys.stderr)

    out_path = os.path.join(cwd, f"HANDOVER-{date.today()}.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f"# セッション引き継ぎ {date.today()} (trigger: {trigger})\n\n")
        f.write(f"transcript: `{transcript_path}`\n\n")
        f.write("## 会話ログ（textのみ抜粋）\n\n")
        for m in messages:
            role_label = "**User**" if m["role"] == "user" else "**Claude**"
            text = m["text"]
            if len(text) > 300:
                text = text[:300] + "…（省略）"
            f.write(f"### {role_label}\n{text}\n\n")

    print(f"Handover saved: {out_path}", file=sys.stderr)

if __name__ == "__main__":
    main()
