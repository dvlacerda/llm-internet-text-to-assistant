# Step 3: tiny transformer (run locally on CPU)

Commands, run from this folder:

```bash
python -m venv venv
# Windows: venv\Scripts\activate     macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python train.py          # about 60 s of training; prints step | loss | elapsed time | tokens/second and streams samples
python sample_sky.py     # 100 completions of "The sky is" -> outputs/sky_completions.txt
python sample_corpus.py  # 100 completions of a sentence beginning taken from the corpus -> outputs/corpus_completions.txt
```

**Inputs:**
- `../01_training_data/fineweb_corpus.txt`
- `../02_text_representation/fineweb_tokens.txt`

**Code:**
- `common.py` holds the model, the vocabulary remapping and the streaming generation.
- `train.py` checks that the token IDs match the corpus, using the o200k_base (GPT-4o) tokenizer.

**Outputs in `outputs/`, from the run on 30 November 2026:**
- `training_log.txt`
- `console_output.txt`
- `loss_plot.png`
- `generated_samples.txt`
- `model_checkpoint.pt`
- `sky_completions.txt`: failed, because " sky" is not in the 1,814-token vocabulary
- `corpus_completions.txt`
