# Arabic-Marine-Terminology-NLP
Arabic Morphological Analysis and Marine Terminology Extraction using CAMeL Tools
# Step 2: CAMeL Tools morphological analysis and grammatical filtering

This is a **ready-to-run implementation**, not a completed CAMeL experiment. CAMeL Tools/model data were unavailable in the execution environment, and the installation attempt timed out. The script fails explicitly rather than presenting guessed POS tags as model output.

## Input
`data/development.csv`: 110 paragraphs from the boat-rental Word document. The yacht-entry test file is not included or accessed.

## Install in Google Colab (internet enabled)
```bash
pip install 'camel-tools>=1.5,<2' pandas
camel_data -i disambig-mle-calima-msa-r13
python run_camel_step2.py
```

Depending on installed CAMeL Tools version, `camel_data -i disambig-mle-calima-msa-r13` may need to be replaced by the current MLE disambiguator resource name listed by `camel_data -l`. The script uses `MLEDisambiguator.pretrained('calima-msa-r13')`.

## Processing
1. Normalize Arabic letter forms and remove diacritics for token lookup.
2. Tokenize Arabic words within each development paragraph.
3. Use CAMeL MLE disambiguator to obtain context-dependent POS and lemma analyses.
4. Generate 2- to 4-token candidate phrases.
5. Keep only patterns whose POS are noun / proper noun / adjective and contain a noun.
6. Export tagged tokens, all candidates, and nominal-pattern candidates.

## Limitations
- This is a deliberately conservative nominal-pattern filter; it misses terms containing prepositions and some legitimate Arabic structures.
- The word tokenizer is orthographic and does **not** segment clitics. For full clitic-aware processing, integrate CAMeL morphological tokenization separately.
- MLE disambiguation is not guaranteed correct, especially in regulatory domain text.
- The script does not compute C-value (step 3) or test metrics.
- Do not run on `test_heldout.csv` until methodology is frozen and gold annotations are ready.
