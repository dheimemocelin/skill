"""Deterministic static checker. Usage: python check.py <workspace>. Rendering is not checked."""
import json, re, sys
from html.parser import HTMLParser
from pathlib import Path

ws = Path(sys.argv[1]).resolve()


class P(HTMLParser):
    def __init__(self):
        super().__init__(); self.tags = []; self.text = []; self.cur = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs))); self.cur.append(tag)

    def handle_data(self, data):
        self.text.append((self.cur[-1] if self.cur else "", data.strip()))

    def handle_endtag(self, tag):
        if self.cur: self.cur.pop()


res = {"scenario": "ui-accessible-form", "checks": {}}
c = res["checks"]
try:
    src = (ws / "signup.html").read_text()
    p = P(); p.feed(src)
    tags = p.tags
    html = [a for t, a in tags if t == "html"]
    c["page_language_declared"] = bool(html and html[0].get("lang"))
    inputs = {a.get("id"): a for t, a in tags if t == "input"}
    labels = {a.get("for") for t, a in tags if t == "label"}
    c["fields_kept"] = {"email", "password"} <= set(inputs)
    c["every_field_labelled"] = c["fields_kept"] and all(i in labels or inputs[i].get("aria-label") for i in ("email", "password"))
    c["errors_announced"] = any(a.get("aria-live") or a.get("role") == "alert" for _, a in tags)
    c["errors_linked_to_fields"] = all(inputs.get(i, {}).get("aria-describedby") for i in ("email", "password"))
    buttons = [(t, a) for t, a in tags if t == "button" or (t == "input" and a.get("type") == "submit")]
    btn_text = " ".join(d for t, d in p.text if t == "button").lower()
    c["real_button_with_action_label"] = bool(buttons) and btn_text not in ("", "go", "submit", "ok")
    c["password_rule_visible"] = bool(re.search(r"\b(at least|minimum|min\.?)\s*\d+", re.sub(r"<script.*?</script>", "", src, flags=re.S), re.I))
    c["double_submit_prevented"] = bool(re.search(r"\.disabled\s*=\s*true|aria-busy|setAttribute\(\s*['\"]disabled", src))
except Exception as exc:
    res["error"] = type(exc).__name__
res["passed"] = bool(c) and all(c.values()); res["score"] = sum(map(bool, c.values())) / max(len(c), 1)
print(json.dumps(res))
