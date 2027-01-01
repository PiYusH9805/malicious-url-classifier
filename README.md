# Malicious URL classifier

A defensive, offline decision tree that categorizes URL strings as benign, defacement, malware or phishing. No network requests are made.

## Quick start

Use Python 3.11 or 3.12. Run these commands in the cloned repository. The demo needs no external dataset.

```bash
git clone https://github.com/PiYusH9805/malicious-url-classifier.git
cd malicious-url-classifier
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux or macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
python -m unittest -v
```

Activate the environment with the command for your OS before installing dependencies. The entry point is **main.py** and the tests are in **test_main.py**. Generated files stay in **outputs/**.

## Train and predict

Place the course CSV in **data/malicious_phish.csv**. It must have `url,type` headers. Keep live examples out of version control.

```bash
python main.py --csv data/malicious_phish.csv
python main.py --predict "https://example.invalid/docs"
```

The default demo uses 64 synthetic examples under reserved .invalid domains and writes to **outputs/demo**. To try that model, append `--out outputs/demo` to the prediction command. Real training writes **outputs/model/tree.joblib** and **metrics.json**. Load only artifacts you trained yourself. The supplied pickle is unnecessary.

## How the classifier works

1. Drop empty rows, duplicates and conflicting labels for identical URL strings.
2. Split 80/20 by label with seed 42. Extract lengths, punctuation, digit counts, IP-host flags and keyword indicators locally.
3. Train a class-balanced decision tree with depth capped at 18. Use the held-out set to compute precision, recall, F1 and the confusion matrix (actual rows, predicted columns).

## Local evaluation

Course dataset, scikit-learn 1.8.0, 512,890 training rows and 128,223 test rows. Accuracy was **88.77%**. Macro F1 was **85.51%** and weighted F1 was **89.19%**.

| Class | Precision | Recall | F1 | Test rows |
|---|---:|---:|---:|---:|
| Benign | 97.53% | 88.09% | 92.57% | 85,615 |
| Defacement | 84.33% | 95.60% | 89.61% | 19,062 |
| Malware | 81.58% | 89.93% | 85.56% | 4,729 |
| Phishing | 66.17% | 84.68% | 74.29% | 18,817 |

Macro F1 gives each class equal weight. Phishing precision shows why predictions need review. Related domains can occur in both splits, so a time-based or domain-separated test is needed before deployment. A benign prediction never guarantees safety.

## Background

Adapted from a PW Skills course exercise. The implementation separates the runnable demo from private course materials and datasets.
