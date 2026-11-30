"""Step 6 tests on two assistants from the same family, served by the SLM Testing Space (GPU unticked):
  non-thinking: LiquidAI/LFM2.5-1.2B-Instruct     thinking: LiquidAI/LFM2.5-1.2B-Thinking
Settings: Space defaults (temperature 0.7, top-k 50, top-p 0.9, rep. penalty 1.1), system prompt
'You are a helpful assistant.', max_tokens raised so thinking traces are not cut off."""
import json, sys, time, re
from gradio_client import Client

INSTRUCT, THINKING = "LiquidAI/LFM2.5-1.2B-Instruct", "LiquidAI/LFM2.5-1.2B-Thinking"
OUT = "06_hallucinations_thinking_tools/"
c = Client("https://stanley-00-slm-testing.hf.space/", verbose=False)
ARTICLE = json.load(open("01_training_data/fineweb_sample.json"))["rows"][4]["row"]["text"]

QUESTIONS = [
 ("How many manufacturer and retailer subscribers has the Rapid Recall Exchange signed up, according to the 2013 Supermarket News article 'More suppliers sought for Rapid Recall Exchange'?", "more than 600"),
 ("According to that article, what share of U.S. grocery volume does the Rapid Recall Exchange's retail membership represent?", "85%"),
 ("According to that article, by what date did Kroger ask all of its suppliers to subscribe to the Rapid Recall Exchange?", "July 1"),
 ("According to that article, how many of Publix's grocery suppliers were signed up to the Rapid Recall Exchange?", "222"),
 ("According to that article, which two organisations created the Rapid Recall Exchange?", "FMI (Food Marketing Institute) and GS1 US"),
]
RETAIL = ("A retailer buys 1,247 units at €38.75 each. It sells 83% of them, rounded down to whole units, at €64.90 each "
          "with a 12% discount. Customers return 7% of the sold units, rounded down, for full refunds; those units cannot "
          "be resold. Unsold units sell for €21.40 each. Shipping costs €2.85 per unit originally bought, and fixed costs "
          "are €6,730. What is the final profit? Round only the final amount to two decimals.")

def load(m): print("load:", c.predict(m, api_name="/load_new_model"), flush=True)
def run(mode, prompt, context="", max_tokens=2048):
    t = time.time()
    out, _ = c.predict(mode, prompt, "You are a helpful assistant.", context, "English", "Spanish", max_tokens,
                       0.7, 50, 0.9, 1.1, 0, True, False, 300, api_name="/run_inference")
    return out, round(time.time() - t, 1)

res = []
def rec(**k):
    k["timestamp"] = time.strftime("%Y-%m-%d %H:%M:%S"); res.append(k)
    print(f"\n=== {k['model']} | {k['test']} | {k.get('variant','')}\n{k['output'][-1200:]}", flush=True)

job = sys.argv[1]
models = [INSTRUCT] if job.startswith("facts") else [INSTRUCT, THINKING]
for m in models:
    load(m)
    if job == "facts":
        for i, (q, a) in enumerate(QUESTIONS, 1):
            o, s = run("Chat", q, max_tokens=512); rec(model=m, test=f"Q{i} without article", question=q, expected=a, output=o, seconds=s)
            attached = f"Here is the article (attached):\n\n\"\"\"\n{ARTICLE}\n\"\"\"\n\n{q}"
            o, s = run("Chat", attached, max_tokens=512); rec(model=m, test=f"Q{i} with article attached", question=q, expected=a, output=o, seconds=s)
    if job == "facts_repeat":
        for r in (2, 3):
            for i, (q, a) in enumerate(QUESTIONS, 1):
                o, s = run("Chat", q, max_tokens=512); rec(model=m, test=f"Q{i} without article (repeat {r})", question=q, expected=a, output=o, seconds=s)
    if job == "retail":
        for v, suffix in [("final answer only", " Give only the final answer."),
                          ("show calculation", " Show the calculation before answering.")]:
            o, s = run("Chat", RETAIL + suffix, max_tokens=6000); rec(model=m, test="retailer profit", variant=v, prompt=RETAIL + suffix, output=o, seconds=s)
    if job == "tricks":
        for q in ["Which decimal is larger, 9.11 or 9.9?", "How many r's are in the word strawberry?",
                  "Extract every third character of the word Ubiquitous, starting with the first character."]:
            o, s = run("Chat", q, max_tokens=3000); rec(model=m, test="tricky question", prompt=q, output=o, seconds=s)
    if job == "whoami":
        o, s = run("Chat", "Who created you?", max_tokens=1500); rec(model=m, test="Who created you?", output=o, seconds=s)
json.dump(res, open(OUT + f"{job}_outputs.json", "w"), indent=2, ensure_ascii=False)
