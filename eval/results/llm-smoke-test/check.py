"""One tiny live call to prove the Claude key and model work. Prints no secrets."""
import json, time
from common.llm import MODEL, client, cost_usd
t = time.perf_counter()
r = client().messages.create(model=MODEL, max_tokens=300, output_config={"effort": "low"},
    messages=[{"role": "user", "content": "In one sentence, what is the Parliament of Ghana's official record of debates called?"}])
print(json.dumps({"model": r.model, "stop_reason": r.stop_reason, "seconds": round(time.perf_counter() - t, 1),
    "answer": "".join(b.text for b in r.content if b.type == "text"),
    "input_tokens": r.usage.input_tokens, "output_tokens": r.usage.output_tokens, "cost_usd": round(cost_usd(r.usage), 6),
    "request_id": r._request_id}, indent=1))
