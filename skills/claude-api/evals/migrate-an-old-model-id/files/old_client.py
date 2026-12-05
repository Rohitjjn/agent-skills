import anthropic

client = anthropic.Anthropic()
resp = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    max_tokens=1024,
    temperature=0.7,
    messages=[{"role": "user", "content": "Summarise the attached report in three bullets."}],
)
print(resp.content[0].text)
