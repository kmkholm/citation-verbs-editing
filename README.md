# Citation verbs in edited sentences

Sentences with a citation, their versions by professional editors and by seven language models,
and the code that follows each citation verb from the source to the edited sentence.

## Data
- `data/sample2000.jsonl`: 2,000 source sentences with their citation verbs. 1,200 come from AESW
  (`after` holds the version of the professional editor) and 800 from PLOS ONE (`doc` holds the DOI).
- `data/edited/<model>.jsonl`: the edited sentences. `id` refers to the source sentence, `p` is the
  instruction (`proofread` or `polish`) and `reply` is the edited sentence.

| File | Model | Setting |
|---|---|---|
| opus56 | claude-opus-5-6 | default temperature, adaptive reasoning, low effort |
| sonnet55 | claude-sonnet-5-5 | default temperature |
| haiku55 | claude-haiku-5-5 | default temperature |
| gemma4 | google/gemma-4-31B-it | temperature 0 |
| qwen25 | Qwen/Qwen2.5-72B-Instruct | temperature 0 |
| llama33 | meta-llama/Llama-3.3-70B-Instruct | temperature 0 |
| commanda | CohereLabs/c4ai-command-a-03-2025 | temperature 0 |

The replies were collected in December 2026. Three requests to claude-opus-5-6 were declined and are missing.

## Code
The verb list is in `code/lexicon.py` and the verb classes are in `code/hyland.py`.

    pip install -r requirements.txt
    cd code
    python score.py        # follows each verb, writes results/records.jsonl

`stats.py` also needs two files made from the full AESW data set. Put `train.xml.bz2`, `dev.xml.bz2` and
`test.xml.zip` in `data/aesw_raw`, then run:

    python build.py
    python human_full.py
    python freq.py
    python stats.py

`plos.py`, `plos_sent.py` and `sample.py` rebuild the sample, and `gen.py` collects the edited sentences
(it needs API keys, read from the user environment variables on Windows).

## Licence
The AESW sentences and the versions derived from them are shared under CC BY-NC-SA 4.0, the licence of the
AESW data set (V. Daudaravicius, Automated Evaluation of Scientific Writing Data Set, 2016), which must be
cited. Its terms also forbid any attempt to identify the authors of the texts. The PLOS ONE sentences come
from articles published under CC BY, and the DOI of each article is given.
