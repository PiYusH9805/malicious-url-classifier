"""Offline URL classification. Never fetch input addresses."""
import argparse
import csv
import ipaddress
import json
from pathlib import Path
from urllib.parse import urlsplit

import joblib
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier


def features(address):
    value = address.strip()
    try:
        parts = urlsplit(value if "://" in value else "//" + value.lstrip("/"))
        host = parts.hostname or ""
    except ValueError:
        host = ""
        parts = urlsplit("")
    try:
        ipaddress.ip_address(host)
        numeric = 1
    except ValueError:
        numeric = 0
    keywords = ("login", "verify", "account", "update", "download", "secure")
    return [len(value), len(host), len(parts.path), len(parts.query), numeric,
            int(parts.scheme == "https"), sum(c.isdigit() for c in value),
            *[value.count(c) for c in ".-@/%?="],
            *[int(word in value.lower()) for word in keywords]]


def fit(rows, out):
    unique = {}
    for row in rows:
        key = (row["url"] or "").strip()
        label = (row["type"] or "").strip().lower()
        if key and label:
            unique[key] = label if unique.get(key, label) == label else None
    pairs = [(url, label) for url, label in unique.items() if label]
    if len(set(label for _, label in pairs)) < 2:
        raise ValueError("Need multiple labels and enough rows for a stratified split.")
    urls, labels = zip(*pairs)
    train, test, y_train, y_test = train_test_split(
        urls, labels, test_size=0.2, stratify=labels, random_state=42)
    model = DecisionTreeClassifier(max_depth=18, class_weight="balanced", random_state=42)
    model.fit([features(x) for x in train], y_train)
    predicted = model.predict([features(x) for x in test])
    metrics = classification_report(y_test, predicted, output_dict=True, zero_division=0)
    metrics["labels"] = model.classes_.tolist()
    metrics["confusion_matrix"] = confusion_matrix(y_test, predicted, labels=model.classes_).tolist()
    metrics.update(train_rows=len(train), test_rows=len(test))
    out.mkdir(parents=True, exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    joblib.dump(model, out / "tree.joblib")
    return metrics


def demo():
    for i in range(16):
        for label, path in [("benign", "docs"), ("phishing", "verify/login"),
                            ("malware", "download/file.exe"), ("defacement", "page/changed")]:
            yield {"url": f"https://sample{i}.invalid/{path}", "type": label}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--csv", type=Path)
    group.add_argument("--predict")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    out = args.out or Path("outputs/model" if args.csv or args.predict else "outputs/demo")
    if args.predict:
        model = joblib.load(out / "tree.joblib")
        print(model.predict([features(args.predict)])[0])
    else:
        if args.csv:
            with args.csv.open(encoding="utf-8-sig", newline="") as stream:
                report = fit(csv.DictReader(stream), out)
        else:
            print("Synthetic demo only. Do not use these scores as benchmarks.")
            report = fit(demo(), out)
        print(out, report["train_rows"], report["test_rows"], report["macro avg"])