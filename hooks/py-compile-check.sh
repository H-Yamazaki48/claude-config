#!/bin/bash
# PostToolUse hook: Python syntax check after Edit/Write
# Reads JSON from stdin, extracts file_path, runs py_compile on .py files only

INPUT=$(cat)
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // empty')

# Skip if no file path or not a .py file
if [[ -z "$FILE_PATH" || "$FILE_PATH" != *.py ]]; then
  exit 0
fi

# Skip if file doesn't exist (e.g., deleted)
if [[ ! -f "$FILE_PATH" ]]; then
  exit 0
fi

# Run syntax check
RESULT=$(python3 -m py_compile "$FILE_PATH" 2>&1)
EXIT_CODE=$?

if [ $EXIT_CODE -ne 0 ]; then
  echo "{\"decision\": \"block\", \"reason\": \"Syntax error in $FILE_PATH: $RESULT\"}"
fi

exit 0
