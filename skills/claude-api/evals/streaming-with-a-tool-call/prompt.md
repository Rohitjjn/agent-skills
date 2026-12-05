---
tags: [claude-api]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Write me a Python script using the Anthropic SDK that streams a reply and handles a tool call to a get_weather(city) function, then continues the conversation with the result.
