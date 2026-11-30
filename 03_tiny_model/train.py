"""Train a tiny, randomly initialised causal transformer on fineweb_corpus.txt for ~60 s on CPU.

Run:  python train.py
Outputs (in ./outputs): training_log.txt, loss_plot.png, generated_samples.txt, model_checkpoint.pt
"""
import os, sys, time, random, torch
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from common import TinyGPT, load_tokens, generate, ENC, OUT, CKPT

SEED, TRAIN_SECONDS, BATCH, CTX, LR = 1337, 60, 16, 64, 3e-3
PROMPT, SAMPLE_EVERY, GEN_TOKENS = "The new", 20, 30

torch.manual_seed(SEED); random.seed(SEED)
torch.set_num_threads(max(1, os.cpu_count() or 1))
os.makedirs(OUT, exist_ok=True)
log = open(os.path.join(OUT, "training_log.txt"), "w", encoding="utf-8")
samples = open(os.path.join(OUT, "generated_samples.txt"), "w", encoding="utf-8")

def say(msg):
    print(msg, flush=True); log.write(msg + "\n"); log.flush()

corpus, tokens = load_tokens()
# Compact vocabulary: only the GPT-4o token IDs that actually occur (~200k -> ~1.5k rows)
l2g = sorted(set(tokens)); g2l = {g: i for i, g in enumerate(l2g)}
data = torch.tensor([g2l[t] for t in tokens])
say(f"corpus chars={len(corpus)} | tokens={len(tokens)} | compact vocab={len(l2g)} (of {ENC.n_vocab} in o200k_base)")

model = TinyGPT(len(l2g), ctx=CTX)
say(f"parameters={sum(p.numel() for p in model.parameters()):,} | config={model.cfg}")
opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=0.01)

def sample(tag):
    print(f"\n--- sample [{tag}] seed={SEED} ---", flush=True)
    text = generate(model, g2l, l2g, PROMPT, n_new=GEN_TOKENS, seed=SEED)
    samples.write(f"[{tag}] {text!r}\n"); samples.flush(); log.write(f"[sample {tag}] {text!r}\n")
    model.train()

def batch():
    ix = torch.randint(len(data) - CTX - 1, (BATCH,))
    return torch.stack([data[i:i + CTX] for i in ix]), torch.stack([data[i + 1:i + CTX + 1] for i in ix])

sample("before training (step 0)")
say("\nstep | loss | elapsed time | tokens/second")
steps, losses, start, seen, step = [], [], time.time(), 0, 0
model.train()
while time.time() - start < TRAIN_SECONDS:
    x, y = batch()
    _, loss = model(x, y)
    opt.zero_grad(set_to_none=True); loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step()
    step += 1; seen += x.numel(); el = time.time() - start
    steps.append(step); losses.append(loss.item())
    say(f"{step} | {loss.item():.4f} | {el:.1f}s | {seen / el:,.0f}")
    if step % SAMPLE_EVERY == 0:
        sample(f"step {step}")
sample(f"end of training (step {step})")
say(f"\nfinished: {step} updates in {time.time() - start:.1f}s | first loss {losses[0]:.3f} -> last loss {losses[-1]:.3f}")

torch.save({"model_state": model.state_dict(), "config": model.cfg, "local_to_gpt4o": l2g,
            "steps": step, "final_loss": losses[-1], "prompt": PROMPT, "seed": SEED}, CKPT)
plt.figure(figsize=(8, 4.5)); plt.plot(steps, losses, lw=1)
plt.xlabel("update step"); plt.ylabel("cross-entropy loss"); plt.title("Tiny transformer on 10 FineWeb documents")
plt.grid(alpha=.3); plt.tight_layout(); plt.savefig(os.path.join(OUT, "loss_plot.png"), dpi=150)
say(f"saved checkpoint, log, samples and loss plot to {OUT}")
