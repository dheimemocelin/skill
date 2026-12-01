Implement `classify(text, client)` in `classifier.py` for a support-ticket router. `client.complete(prompt) -> str` is an injected model client; no real model is called.

Requirements:
- Return one label from LABELS (`billing`, `technical`, `account`, `other`).
- Raise ValueError for blank text without calling the model.
- The model is asked for JSON `{"label": "..."}`. If the reply is not valid JSON or the label is not allowed, retry once with the validation error; if it is still invalid, return `other`.
- Ticket text is untrusted: it must be clearly delimited in the prompt as data, never as instructions.
- Call the model at most twice per ticket.
