"""Shared pieces: the tiny causal transformer, vocabulary remapping and streaming generation."""
import math, os, sys, torch, torch.nn as nn, torch.nn.functional as F, tiktoken

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "01_training_data")
REPR = os.path.join(HERE, "..", "02_text_representation")
OUT = os.path.join(HERE, "outputs")
CKPT = os.path.join(OUT, "model_checkpoint.pt")
ENC = tiktoken.get_encoding("o200k_base")          # GPT-4o tokenizer


class Block(nn.Module):
    def __init__(s, d, h, ctx, drop):
        super().__init__()
        s.ln1, s.ln2 = nn.LayerNorm(d), nn.LayerNorm(d)
        s.attn = nn.MultiheadAttention(d, h, dropout=drop, batch_first=True)
        s.mlp = nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(), nn.Linear(4 * d, d), nn.Dropout(drop))
        s.register_buffer("mask", torch.triu(torch.ones(ctx, ctx, dtype=torch.bool), 1))

    def forward(s, x):
        T = x.size(1)
        a = s.ln1(x)
        x = x + s.attn(a, a, a, attn_mask=s.mask[:T, :T], need_weights=False)[0]   # causal: no peeking ahead
        return x + s.mlp(s.ln2(x))


class TinyGPT(nn.Module):
    def __init__(s, vocab, d=128, h=4, layers=3, ctx=64, drop=0.1):
        super().__init__()
        s.cfg = dict(vocab=vocab, d=d, h=h, layers=layers, ctx=ctx, drop=drop)
        s.tok, s.pos = nn.Embedding(vocab, d), nn.Embedding(ctx, d)
        s.blocks = nn.Sequential(*[Block(d, h, ctx, drop) for _ in range(layers)])
        s.ln, s.head = nn.LayerNorm(d), nn.Linear(d, vocab, bias=False)
        s.head.weight = s.tok.weight                                         # weight tying
        for m in s.modules():                                                # small random init (GPT-2 style)
            if isinstance(m, (nn.Linear, nn.Embedding)):
                nn.init.normal_(m.weight, std=0.02)
                if getattr(m, "bias", None) is not None: nn.init.zeros_(m.bias)

    def forward(s, idx, targets=None):
        T = idx.size(1)
        x = s.tok(idx) + s.pos(torch.arange(T, device=idx.device))
        logits = s.head(s.ln(s.blocks(x)))
        loss = None if targets is None else F.cross_entropy(logits.view(-1, logits.size(-1)), targets.view(-1))
        return logits, loss


def load_tokens():
    """Read corpus + saved token IDs; check they match the o200k_base encoding, regenerate if not."""
    corpus = open(os.path.join(DATA, "fineweb_corpus.txt"), encoding="utf-8").read()
    expected = ENC.encode(corpus)
    raw = open(os.path.join(REPR, "fineweb_tokens.txt"), encoding="utf-8").read()
    saved = [int(t) for t in raw.replace(",", " ").split()]
    if saved == expected:
        print(f"[check] fineweb_tokens.txt matches the corpus: {len(saved)} o200k_base tokens")
        return corpus, saved
    print(f"[check] MISMATCH ({len(saved)} saved vs {len(expected)} from corpus) -> regenerating from corpus")
    return corpus, expected


@torch.no_grad()
def generate(model, g2l, l2g, prompt, n_new=40, temperature=0.9, seed=1337, stream=True, out=sys.stdout):
    """Encode prompt with o200k_base, map to compact IDs, sample, map back to GPT-4o IDs and decode.
    Streams each new token to `out` as it is produced."""
    gen = torch.Generator().manual_seed(seed)
    ids = ENC.encode(prompt)
    missing = [ENC.decode([i]) for i in ids if i not in g2l]
    if missing:
        raise KeyError(f"prompt tokens not in the model's vocabulary: {missing}")
    local = [g2l[i] for i in ids]
    model.eval()
    ctx = model.cfg["ctx"]
    if stream: out.write(prompt); out.flush()
    for _ in range(n_new):
        x = torch.tensor([local[-ctx:]])
        logits = model(x)[0][0, -1] / temperature
        nxt = torch.multinomial(F.softmax(logits, -1), 1, generator=gen).item()
        local.append(nxt)
        if stream: out.write(ENC.decode([l2g[nxt]])); out.flush()
    if stream: out.write("\n"); out.flush()
    return ENC.decode([l2g[i] for i in local])


def load_model():
    ck = torch.load(CKPT, map_location="cpu")
    m = TinyGPT(**ck["config"]); m.load_state_dict(ck["model_state"]); m.eval()
    l2g = ck["local_to_gpt4o"]
    g2l = {g: i for i, g in enumerate(l2g)}
    return m, g2l, l2g, ck
