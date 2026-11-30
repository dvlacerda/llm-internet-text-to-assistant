"""Step 4: query the SLM Testing Space (https://stanley-00-slm-testing.hf.space/) through its own
Gradio API with exactly the UI settings: model loaded via 'Load Model', GPU unticked (gpu=False),
default sampling settings (max_tokens 256, temperature 0.7, top_k 50, top_p 0.9, rep. penalty 1.1)."""
import json, sys, time
from gradio_client import Client

BASE, INSTRUCT = "HuggingFaceTB/SmolLM2-135M", "HuggingFaceTB/SmolLM2-135M-Instruct"
c = Client("https://stanley-00-slm-testing.hf.space/", verbose=False)

def load(model):
    print("load:", c.predict(model, api_name="/load_new_model"), flush=True)

def run(mode, prompt, system="You are a helpful assistant."):
    out, _ = c.predict(mode, prompt, system, "", "English", "Spanish", 256, 0.7, 50, 0.9, 1.1, 0, True,
                       False, 120, api_name="/run_inference")
    return out

results = []
def record(model, mode, prompt, rep, out):
    results.append(dict(model=model, mode=mode, prompt=prompt, run=rep, output=out,
                        timestamp=time.strftime("%Y-%m-%d %H:%M:%S")))
    print(f"\n=== {model} | {mode} | run {rep} | {prompt[:50]!r}\n{out}", flush=True)

job = sys.argv[1]
if job == "compare":
    for model, mode in [(BASE, "Completion"), (INSTRUCT, "Chat")]:
        load(model)
        for p in ["What is 2+2?", "Here is my top 10 list of landmarks to see in Paris:"]:
            for r in (1, 2, 3):
                record(model, mode, p, r, run(mode, p))
    json.dump(results, open("04_base_vs_assistant/base_vs_instruct_outputs.json", "w"), indent=2, ensure_ascii=False)
elif job == "prompting":
    load(BASE)
    conv = open("04_base_vs_assistant/sky_conversation_prompt.txt", encoding="utf-8").read()
    record(BASE, "Completion", "Why is the sky blue?", 1, run("Completion", "Why is the sky blue?"))
    record(BASE, "Completion", conv, 1, run("Completion", conv))
    for y in (2020, 2026):
        p = f"The {y} Nobel Prize in Economic Sciences was awarded to"
        for r in (1, 2, 3):
            record(BASE, "Completion", p, r, run("Completion", p))
    json.dump(results, open("04_base_vs_assistant/prompting_and_cutoff_outputs.json", "w"), indent=2, ensure_ascii=False)
