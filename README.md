# From internet text to an AI assistant

AI in Accounting and Business – case work, Diogo Lacerda.
This repository holds every file created for the case, following the steps in the case description (based on Karpathy's *Deep Dive into LLMs like ChatGPT*). All model outputs are saved verbatim. Nothing in the result files was written by hand.

| Step | Folder | Main files |
|---|---|---|
| 1. Training data | `01_training_data/` | `fineweb_sample.json`, `fineweb_corpus.txt` |
| 2. Text representation | `02_text_representation/` | `fineweb_bits.txt`, `fineweb_bytes.txt`, `fineweb_tokens.txt` |
| 3. Train a small model | `03_tiny_model/` | `train.py`, `requirements.txt`, `outputs/` (log, loss plot, samples, checkpoint, `sky_completions.txt`, `corpus_completions.txt`) |
| 4. Base model and assistant | `04_base_vs_assistant/` | `base_vs_instruct_outputs.md`, `prompting_and_cutoff_outputs.md` |
| 5. Supervised fine-tuning | `05_sft/` | `conversations.json` |
| 6. Hallucinations, thinking and tools | `06_hallucinations_thinking_tools/` | `facts_*.md`, `whoami_outputs.md`, `retail_outputs.md`, `tricks_outputs.md`, `executed_code_results.txt` |
| 7. Run a model locally | `07_local_model/` | `local_model.png` |
| Helper scripts | `scripts/` | scripts that produced steps 1, 2, 4 and 6 |

---

## 1. Training data

- I explored the FineWeb topic map. FineWeb is about 15 trillion tokens of filtered Common Crawl web text.
- I downloaded 10 rows from `HuggingFaceFW/fineweb`, config `sample-10BT`, split `train`, offset 0, through the datasets-server link in the case. They are saved as `fineweb_sample.json`.
- `scripts/make_corpus.py` takes only the `text` fields and keeps their original order. It replaces line breaks with spaces and joins the documents with a single space. The result is `fineweb_corpus.txt`: 22,044 characters in UTF-8.
- **Observation:** the documents are ordinary web pages. They include a forum post, a cancer news portal, a food-safety trade article, a college sports page, a Fairfax County restaurant-inspection list and an artist's page. A model trained on such text learns whatever the web says, including spam, boilerplate and outdated facts. For business use, the model's "knowledge" reflects the web at the time of the crawl, not current market conditions.

## 2. Text representation

- **First sentence:** `|Viewing Single Post From: Spoilers for the Week of February 11th| |Lil||Feb 1 2013, 09:58 AM| Don't care about Chloe/Taniel/Jen-Jen.` It is 133 characters long and takes 133 bytes, because it is plain ASCII.
- `fineweb_bits.txt` gives each byte as 8 bits, separated by spaces. This matches CyberChef's *To Binary (Space, 8)*. `fineweb_bytes.txt` gives the same bytes as decimal numbers (0–255), matching CyberChef's *To Decimal (Space)*.
- `fineweb_tokens.txt` holds the GPT-4o token IDs (`o200k_base`, the same tokenizer Tiktokenizer uses by default) for the whole corpus. That is **4,731 tokens for 22,044 characters**, about 4.7 characters per token.
- **Why it matters:** models see tokens, not letters. That explains why counting the r's in "strawberry" is unreliable (see step 6). Token count also drives API cost and context-window limits.

## 3. Train a small model

`03_tiny_model/train.py` uses `common.py` and `requirements.txt`, and runs locally on CPU:

- It uses the `o200k_base` tokenizer and reads `fineweb_corpus.txt` and `fineweb_tokens.txt`. It checks that the saved IDs equal the encoding of the corpus and regenerates them if they don't. In this run they matched: 4,731 tokens.
- It remaps the GPT-4o IDs that actually occur into a **compact vocabulary of 1,814 tokens** (out of 200,019), then maps them back for decoding.
- The model is a tiny, randomly initialised causal transformer: 3 layers, 4 heads, width 128, 64-token context, **835,456 parameters**.
- It trains for about 60 seconds and prints `step | loss | elapsed time | tokens/second` live.
- It samples from the same beginning ("The new") with the same seed (1337) before training, every 20 updates and at the end, streaming the tokens as they appear.
- It saves `outputs/training_log.txt`, `loss_plot.png`, `generated_samples.txt` and `model_checkpoint.pt`.

Run on my computer (CPU, 2 threads): **1,064 updates in 60.1 s, about 18–20k tokens/s. Loss fell from 7.53 to 0.12.**

- The starting loss of 7.53 is ln(1,814). An untrained model guesses uniformly over the vocabulary.
- Before training, the sample is random words: *"The new focused received restrict Fox nothing retail produce…"*
- After 1,000 updates, the sample is fluent text copied from the corpus: *"…complementary therapies, adapted from The Complete Guide to Complementary… Mohs surgery provides a tissue-sparing approach to skin cancer surgery"*

A loss of 0.12 on 4,731 tokens means the model has **memorised** the corpus. It has not learned general language. There is too little data for that.

**Testing the trained model**

- `sample_sky.py`: *The sky is …* fails because the token " sky" never appears in the corpus, so it is not in the model's vocabulary. The error is recorded in `sky_completions.txt`.
- `sample_corpus.py`: this script picks a short sentence that appears exactly in the corpus and has a common opening: *"The exchange's retail membership represents 85% of U.S."* It checks that every token of the beginning (*"The exchange's retail"*) is in the vocabulary, then writes 100 completions to `corpus_completions.txt`. Most completions reproduce the original continuation ("…85% of U.S. grocery volume — including 21 of the 24 largest…"). A few branch off.
- This is regurgitation in miniature: a model can repeat its training data word for word.

## 4. Base model and assistant

I used the SLM Testing Space with *Use GPU* unticked (`gpu=False`) and default sampling: max 256 tokens, temperature 0.7, top-k 50, top-p 0.9, repetition penalty 1.1. I sent the requests through the Space's own Gradio API (`scripts/slm_testing.py`) so that every output is captured exactly. The interface reported *Speed … (CPU)*.

| Prompt (3 runs each) | SmolLM2-135M (base, Completion) | SmolLM2-135M-Instruct (Chat) |
|---|---|---|
| *What is 2+2?* | Continues the document instead of answering: twice "A: 4." followed by unrelated quiz questions or equation advice, once a confused calculation. | Answers as an assistant, but the arithmetic explanation is unreliable (e.g. "4 + 4 or simply 8"). |
| *Here is my top 10 list of landmarks to see in Paris:* | Continues a blog post, with repetitive or invented items ("Place of the National Theatre"). | Writes a formatted top-10 list of mostly real landmarks, but with factual errors (e.g. Charles de Gaulle Airport as a sight). |

**Prompting the base model to act as an assistant**

- Asked *Why is the sky blue?* on its own, the base model writes an article-like ramble and then drifts to the Milky Way.
- I gave it a short `Human:`/`Assistant:` conversation ending with `Human: Why is the sky blue?` and `Assistant:` (`sky_conversation_prompt.txt`, written by an LLM as the case instructs). It then answers in the assistant role, with a short bulleted reply.
- The content is still wrong: blue light is scattered, not absorbed. Shaping the document changes the **format** of the output, not the model's knowledge.

**Knowledge cutoff** (base model, 3 runs each)

| Completion prompt | Model output | Reliable source |
|---|---|---|
| The 2020 Nobel Prize in Economic Sciences was awarded to … | Invented names: Shiller/Sachs/Porter/Robinson; "an American scientist who showed that the human body could store energy"; Williamson and Romer | Paul R. Milgrom and Robert B. Wilson, "for improvements to auction theory and inventions of new auction formats" (nobelprize.org) |
| The 2026 Nobel Prize in Economic Sciences was awarded to … | Three different invented answers, one about quantum physics | Robert E. Hall and Michael Woodford, "for microeconomic foundations of macroeconomic stabilisation", announced 12 Oct 2026 (nobelprize.org) |

- The 2026 prize lies after the model's training data, so it cannot know it. It still produces a confident answer, because it is trained to continue text, not to say "I don't know."
- With only 135M parameters, it does not reliably recall the 2020 prize either.

## 5. Supervised fine-tuning

`05_sft/conversations.json` holds three English prompt–reply pairs from `OpenAssistant/oasst1` (train split). For each prompt I took the top-ranked (`rank 0`) assistant reply. Message IDs are kept for traceability. The topics are:

1. monopsony in economics
2. contrastive learning
3. starting astrophotography

SFT data like this, written and ranked by people, is what turns a base model into an assistant. The assistant imitates the style of these human answers.

## 6. Hallucinations, thinking and tools

**Models.** I used two assistants from the same family, both through the SLM Testing Space on CPU (`scripts/assistant_tests.py`):

- **LiquidAI/LFM2.5-1.2B-Instruct**: non-thinking
- **LiquidAI/LFM2.5-1.2B-Thinking**: thinking (shows its reasoning before answering)

Using the same family keeps the comparison fair. Settings were the Space defaults, with system prompt *"You are a helpful assistant."*

**Obscure article.** The article is the 2013 *Supermarket News* piece "More suppliers sought for Rapid Recall Exchange". It is document 5 of the FineWeb sample, an obscure food-safety trade article. I asked five factual questions, first without the article and then with the article attached in the prompt (`facts_outputs.md`). I repeated the no-article questions twice more (`facts_repeat_outputs.md`).

| Question | Correct answer | Without article (3 runs) | With article |
|---|---|---|---|
| Q1 subscribers | more than 600 | 3 × "don't have access" | ✓ more than 600 |
| Q2 share of US grocery volume | 85% | 1 × **invented "0.3%–0.5%"**, 1 × vague claim, 1 × refusal | ✓ 85% |
| Q3 Kroger deadline | July 1 | 3 × "don't have access" | ✓ July 1, but credits a person ("Porter") who is not in the article |
| Q4 Publix suppliers signed up | 222 | 3 × "can't find" | ✓ 222, with a garbled character ("Pبليx") |
| Q5 who created the RRE | FMI and GS1 US | 2 × **invented creators** ("MITRE Corporation and the U.S. Department of Defense"), 1 × refusal | ✓ FMI and GS1 US |

- With the source in context, the model got **5/5**.
- Without it, it often declined, which is good post-training behaviour. When it did not decline, it invented specific-looking facts.
- Even with the article it added small invented details. Answers must be checked against the source.

**Who created you?** (`whoami_outputs.md`)

- Both models avoid naming a creator: "I don't have a creator in the traditional sense…" and "developed through a collaborative process…".
- The model card on Hugging Face says **Liquid AI** developed the LFM2.5 models, with a knowledge cutoff of mid-2024.
- A model's identity is learned from its training data and SFT examples. It is not looked up, so self-reports about identity are unreliable.

**Retailer profit.** Run with executed code in `executed_code_checks.py`; the result is `executed_code_results.txt`.

| Item | Value |
|---|---|
| Units sold | floor(0.83 × 1,247) = **1,035** |
| Units returned | floor(0.07 × 1,035) = **72** |
| Unsold units | 1,247 − 1,035 = **212** (returned units cannot be resold) |
| Net price | 64.90 × 0.88 = €57.112 |
| Profit | 59,110.92 − 4,112.064 + 4,536.80 − 48,321.25 − 3,553.95 − 6,730 = **€930.46** |

| Model | "Give only the final answer" | "Show the calculation before answering" |
|---|---|---|
| LFM2.5-1.2B-Instruct (non-thinking) | €1,467.86 ✗ (148 s; it still wrote out a long calculation) | €7,194.69 ✗ |
| LFM2.5-1.2B-Thinking | no final answer: its reasoning circled around €5,005.81 and hit the token limit ✗ (270 s) | €5,007.21 or similar, cut off ✗ (283 s) |

- No model was correct.
- The thinking model's errors were systematic: it put 83% of 1,247 at 1,034.91 instead of 1,035.01, ignored the refunds, and computed shipping as 3,554.95. It also spent about twice the time and tokens without converging.
- At this model size, "thinking" did not improve accuracy on a multi-step business calculation. Executed code got it right at once.
- The professor's example makes the same point: totals should be calculated by code, not trusted from fluent text.

**Tricky questions vs executed code** (`tricks_outputs.md`, `executed_code_results.txt`)

| Question | Correct (executed code) | Instruct | Thinking |
|---|---|---|---|
| 9.11 or 9.9 larger? | 9.9 | ✓ 9.9 (1 s) | ✓ 9.9 (25 s) |
| r's in strawberry | 3 (positions 3, 8, 9) | ✓ 3 | ✓ 3, spelling the word out letter by letter |
| Every 3rd character of Ubiquitous from the first | **Uqts** | ✗ "U, c, s", then a final answer of "c, s" | ✓ UQTS |

- The thinking model's advantage shows on the character task. It spells the word out token by token, which works around tokenization.
- Code gives the right answer deterministically, in milliseconds, for all three tasks.

## 7. Run a model locally

`07_local_model/local_model.png` shows LM Studio running a small instruct model with its answer to "Tell me a joke about a pelican", with the model name visible.

---

### Reproduce

```bash
pip install -r 03_tiny_model/requirements.txt gradio_client
python scripts/make_corpus.py && python scripts/make_representations.py
cd 03_tiny_model && python train.py && python sample_sky.py && python sample_corpus.py && cd ..
python scripts/slm_testing.py compare && python scripts/slm_testing.py prompting
python scripts/assistant_tests.py facts && python scripts/assistant_tests.py facts_repeat
python scripts/assistant_tests.py whoami && python scripts/assistant_tests.py retail && python scripts/assistant_tests.py tricks
python 06_hallucinations_thinking_tools/executed_code_checks.py
python scripts/json_to_markdown.py
```

Sampled outputs (temperature 0.7) will differ between runs. The files here are from the runs on 30 November 2026.
