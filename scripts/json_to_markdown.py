"""Render the saved JSON outputs as readable Markdown transcripts (no editing of model text)."""
import json, glob, os
for f in sorted(glob.glob("0[46]_*/*_outputs.json")):
    rows = json.load(open(f, encoding="utf-8"))
    md = [f"# {os.path.basename(f)} (verbatim model outputs)\n"]
    for x in rows:
        head = " | ".join(str(x[k]) for k in ("model", "mode", "test", "variant") if x.get(k))
        md.append(f"## {head}" + (f" | run {x['run']}" if "run" in x else ""))
        md.append(f"*{x['timestamp']}*" + (f" · {x['seconds']} s" if "seconds" in x else ""))
        q = x.get("question") or x.get("prompt")
        if q: md.append("**Prompt:**\n\n```text\n" + q + "\n```")
        if x.get("expected"): md.append(f"**Answer in the article:** {x['expected']}")
        md.append("**Output:**\n\n```text\n" + x["output"] + "\n```\n")
    open(f.replace(".json", ".md"), "w", encoding="utf-8").write("\n\n".join(md))
    print("wrote", f.replace(".json", ".md"))
