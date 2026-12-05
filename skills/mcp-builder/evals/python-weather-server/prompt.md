---
tags: [mcp-builder]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Build an MCP server in Python for a weather API with two tools: get_forecast(city, days) and search_city(query). It'll run remotely, so make it HTTP. Existing project already pins mcp<2 in requirements.txt.

Input files: requirements.txt
