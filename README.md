# Arabic Coastal and Marine Terminology Extraction

## Week 13: NLP Research Project

**Student:** Shahad Abdullah Alqahtani  
**Student ID:** 447015718

## 1. Project Overview

This project investigates Arabic terminology extraction in the Saudi Red Sea coastal and marine domain.

It compares two Natural Language Processing (NLP) approaches:

1. **TF-IDF Baseline:** Arabic normalization, n-gram extraction, and TF-IDF ranking.
2. **Enhanced System:** CAMeL Tools morphological analysis, grammatical filtering using Part-of-Speech (POS) tags, and C-value ranking.

The objective is to evaluate whether adding Arabic linguistic analysis and C-value improves multiword terminology extraction compared with a simpler statistical baseline.

The project is designed as a small-scale, reproducible NLP experiment.

## 2. Project Structure

The repository must follow this structure:

```text
final_NLP_Project/
│
├── README.md
├── requirements.txt
├── run_evaluation.py
│
├── data/
│   ├── development.csv
│   ├── test_heldout.csv
│   ├── gold_term_types.csv
│   └── gold_term_occurrences.csv
│
├── results/
│   ├── evaluation_metrics.json
│   ├── TFIDF_baseline_error_analysis.csv
│   ├── CAMeL_POS_CValue_error_analysis.csv
│   ├── baseline_ranked_test_candidates.csv
│   └── enhanced_ranked_test_candidates.csv
│
└── presentation.pptx
```

All files must retain their original names.

The evaluation script reads input files from the `data/` directory and saves outputs to the `results/` directory.

## 3. Dataset Description

The experiment uses two Arabic documents related to Saudi Red Sea maritime activities.

### Development Dataset

File: `data/development.csv`

- Source: Requirements for Recreational Boat Rental Activities.
- Number of paragraphs: 110.
- Purpose: Development of the terminology extraction approach.

### Test Dataset

File: `data/test_heldout.csv`

- Source: Guide for Entering Saudi Arabia by Yachts and Boats.
- Number of paragraphs: 38.
- Purpose: Held-out evaluation.

The datasets are separated at the document level to reduce data leakage.

### Reference Dataset

Files:

- `data/gold_term_types.csv`
- `data/gold_term_occurrences.csv`

The reference set contains researcher-reviewed terminology from the test document.

The evaluation includes 26 unique multiword reference terms containing two to four words.

The reference was reviewed by one researcher. Therefore, no inter-reviewer agreement or Cohen's kappa is reported.

## 4. System Requirements

The project requires:

- Python 3.11 or later
- pandas
- scikit-learn
- CAMeL Tools
- CAMeL morphological disambiguation model

### requirements.txt

The `requirements.txt` file contains:

```text
pandas>=2.0,<3
scikit-learn>=1.3,<2
camel-tools>=1.5,<2
```

CAMeL Tools additionally requires downloadable model data.

The experiment uses the CALIMA MSA R13 morphological disambiguation model.

## 5. Running the Project

The project can be executed using GitHub Codespaces.

### Step 1: Open the Repository

Open the GitHub repository containing the project files.

Select:

**Code → Codespaces**

Open the existing Codespace or create a new one.

### Step 2: Open the Terminal

Inside Codespaces, select:

**Terminal → New Terminal**

### Step 3: Navigate to the Project Directory

If the project is inside the `Week13_NLP_Project` folder, execute:

```bash
cd /workspaces/Arabic-Marine-Terminology-NLP/Week13_NLP_Project
```

If the project files are located directly in the repository root, execute:

```bash
cd /workspaces/Arabic-Marine-Terminology-NLP
```

Confirm the directory contents:

```bash
ls
```

The output should include:

```text
README.md
requirements.txt
run_evaluation.py
data
results
presentation.pptx
```

### Step 4: Install Dependencies

Run:

```bash
python -m pip install -r requirements.txt
```

Wait until installation finishes.

### Step 5: Install CAMeL Tools Model Data

Run:

```bash
camel_data -i light
```

If `camel_data` is not recognized, locate the executable:

```bash
find "$HOME/.local" -type f -name camel_data 2>/dev/null
```

Run the returned executable path with the `-i light` argument.

### Step 6: Verify the Model

Execute:

```bash
python -c 'from camel_tools.disambig.mle import MLEDisambiguator; MLEDisambiguator.pretrained("calima-msa-r13"); print("CAMeL model ready")'
```

Expected output:

```text
CAMeL model ready
```

### Step 7: Run the Baseline

To execute the TF-IDF baseline only:

```bash
python run_evaluation.py
```

The script generates baseline predictions and evaluation metrics.

### Step 8: Run Both Systems

To execute the baseline and enhanced system:

```bash
python run_evaluation.py --enhanced
```

This command runs:

1. TF-IDF baseline extraction.
2. CAMeL morphological analysis.
3. POS-based grammatical filtering.
4. C-value candidate ranking.
5. Evaluation against the reference set.

The default candidate limit is `top-k = 100`.

Do not modify this parameter when reproducing the submitted results.

## 6. Output Files

The evaluation script generates the following files in `results/`.

### evaluation_metrics.json

Contains:

- True Positives (TP)
- False Positives (FP)
- False Negatives (FN)
- Precision
- Recall
- F1-score

### baseline_ranked_test_candidates.csv

Contains terminology candidates ranked using TF-IDF.

### enhanced_ranked_test_candidates.csv

Contains terminology candidates ranked using C-value after CAMeL POS filtering.

### TFIDF_baseline_error_analysis.csv

Contains the baseline system's:

- True Positives
- False Positives
- False Negatives

### CAMeL_POS_CValue_error_analysis.csv

Contains the enhanced system's:

- True Positives
- False Positives
- False Negatives

To display the results:

```bash
cat results/evaluation_metrics.json
```

## 7. Experimental Results

The evaluation uses exact normalized matching of multiword terminology.

The reference set contains 26 multiword term types.

| Metric | TF-IDF Baseline | Enhanced System |
|---|---:|---:|
| Selected Candidates | 10 | 100 |
| True Positives | 3 | 1 |
| False Positives | 7 | 99 |
| False Negatives | 23 | 25 |
| Precision | 30.00% | 1.00% |
| Recall | 11.54% | 3.85% |
| F1-score | 16.67% | 1.59% |

### Main Finding

The enhanced system did not outperform the TF-IDF baseline in this limited experiment.

The results suggest that morphological analysis, grammatical filtering, and C-value ranking do not automatically improve terminology extraction.

However, the systems produced different numbers of candidates: 10 for the baseline and 100 for the enhanced system.

Therefore, this is a descriptive comparison of the implemented configurations, not a controlled comparison using equal candidate budgets.

## 8. Error Analysis

The error analysis identified several challenges.

### Incomplete or Overextended Terms

The enhanced system sometimes generated phrases containing unnecessary words.

For example:

```text
استكمال إجراءات الجمارك والهجرة
```

Instead of the shorter reference term:

```text
إجراءات الجمارك والهجرة
```

### Missing Terms

Some valid reference terms were not extracted correctly.

Examples include:

```text
المنافذ البحرية
ترخيص ملاحة
قائمة الطاقم
```

### Grammatical Filtering Limitations

The POS-based filtering rules focused on noun and adjective patterns.

These rules may exclude valid Arabic terminology containing other grammatical structures.

### C-value Limitations

C-value ranks candidates using frequency, phrase length, and occurrence within longer phrases.

A high C-value does not necessarily indicate that a phrase is a valid domain-specific term.

## 9. Evaluation Methodology

The evaluation uses three standard metrics.

### Precision

```text
Precision = TP / (TP + FP)
```

Precision measures the proportion of extracted candidates that match the reference set.

### Recall

```text
Recall = TP / (TP + FN)
```

Recall measures the proportion of reference terms successfully extracted.

### F1-score

```text
F1 = 2 × Precision × Recall / (Precision + Recall)
```

F1-score balances Precision and Recall.

The evaluation uses exact normalized term-type matching rather than semantic similarity or span-level matching.

## 10. Reproducibility

The experiment supports reproducibility through:

- Document-level development/test separation.
- Documented dependencies.
- A fixed evaluation script.
- Consistent candidate-ranking procedures.
- Saved prediction files.
- Saved evaluation metrics.
- Documented limitations.

The TF-IDF vectorizer is fitted using development data.

The held-out test document is used for final evaluation.

The enhanced system uses unsupervised phrase frequencies from the test document for C-value ranking, without using test reference labels.

No random training seed is required by the current deterministic extraction and evaluation script.

For exact reproduction, the Python environment, installed library versions, and CAMeL model data should remain consistent.

## 11. Limitations

This study has several limitations:

1. The experiment uses only two documents.
2. The evaluation reference was reviewed by one researcher.
3. The reference set was initially seeded using candidate suggestions and may omit valid terms.
4. The baseline and enhanced systems selected different numbers of candidates.
5. Exact matching does not recognize all semantically equivalent terminology variants.
6. POS filtering may reject valid Arabic grammatical structures.
7. C-value may rank incomplete or overextended phrases highly.
8. The results cannot be generalized to all Saudi Red Sea documents.

The original proposal included broader lexicon validation and independent reviewers.

Due to the limited scope and resources of this individual course project, the final experiment uses a single-researcher reference set.

## 12. Project Presentation

The file:

```text
presentation.pptx
```

contains the Week 13 project presentation.

It covers:

1. Research question
2. Dataset
3. Baseline methodology
4. Enhanced methodology
5. Experimental results
6. Error analysis
7. Limitations
8. Conclusion

## 13. Troubleshooting

### Missing Data Files

If Python reports:

```text
FileNotFoundError: data/development.csv
```

Make sure the terminal is opened in the project root directory.

### Missing CAMeL Tools

If Python reports:

```text
ModuleNotFoundError: No module named 'camel_tools'
```

Run:

```bash
python -m pip install -r requirements.txt
```

### Missing Morphological Model

If the CALIMA model cannot be loaded, run:

```bash
camel_data -i light
```

### Only Baseline Results Appear

Run the enhanced evaluation command:

```bash
python run_evaluation.py --enhanced
```

## 14. Conclusion

This project provides a reproducible, small-scale evaluation of Arabic coastal and marine terminology extraction.

Although the enhanced pipeline achieved lower exact-match performance than the TF-IDF baseline, the experiment provides useful evidence about the challenges of Arabic morphological processing, grammatical filtering, candidate boundaries, and statistical term ranking.

The results highlight the importance of careful evaluation and show that adding more linguistic components does not necessarily guarantee better terminology extraction.
