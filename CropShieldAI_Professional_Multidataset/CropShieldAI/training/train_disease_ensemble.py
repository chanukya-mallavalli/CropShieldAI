
"""Train a 38-class PlantVillage disease classifier using local images."""

from pathlib import Path
import argparse
import json

import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parents[1]
DATASET_DIR = BASE / "data" / "disease" / "plantvillage" / "raw" / "color"
OUT = BASE / "models" / "disease_ensemble.joblib"
SUMMARY = BASE / "data" / "disease" / "training_summary.json"

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def extract(img):
    """Extract RGB, statistical and histogram features."""
    img = img.convert("RGB").resize((24, 24))
    x = np.asarray(img, dtype=np.float32) / 255.0

    raw = x.reshape(-1)

    stats = np.array(
        [x[:, :, i].mean() for i in range(3)]
        + [x[:, :, i].std() for i in range(3)],
        dtype=np.float32
    )

    hist = np.concatenate([
        np.histogram(
            x[:, :, i],
            bins=16,
            range=(0, 1),
            density=True
        )[0]
        for i in range(3)
    ]).astype(np.float32)

    return np.concatenate([raw, stats, hist])


def main():
    parser = argparse.ArgumentParser(
        description="Train PlantVillage disease classifier"
    )
    parser.add_argument("--per-class", type=int, default=200)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if args.per_class < 2:
        raise SystemExit("--per-class must be at least 2.")

    if not DATASET_DIR.exists():
        raise SystemExit(f"Dataset folder not found: {DATASET_DIR}")

    try:
        from sklearn.ensemble import (
            ExtraTreesClassifier,
            RandomForestClassifier,
            VotingClassifier
        )
        from sklearn.linear_model import LogisticRegression
        from sklearn.model_selection import train_test_split
        from sklearn.metrics import accuracy_score, classification_report
        import joblib
    except ImportError as error:
        raise SystemExit(
            "Install required packages using pip install -r requirements.txt"
        ) from error

    rng = np.random.default_rng(args.seed)

    class_dirs = sorted(
        folder for folder in DATASET_DIR.iterdir()
        if folder.is_dir()
    )

    if not class_dirs:
        raise SystemExit("No disease-class folders found.")

    print(f"Found {len(class_dirs)} disease classes.")

    selected_images = []
    label_names = []

    for folder in class_dirs:
        images = [
            path for path in folder.iterdir()
            if path.is_file()
            and path.suffix.lower() in IMAGE_EXTENSIONS
        ]

        if len(images) < 2:
            print(f"Skipping {folder.name}: insufficient images.")
            continue

        rng.shuffle(images)
        chosen = images[:args.per_class]

        label = len(label_names)
        label_names.append(folder.name)

        for image_path in chosen:
            selected_images.append((image_path, label))

        print(
            f"{folder.name}: selected {len(chosen)} "
            f"of {len(images)} images"
        )

    if len(label_names) < 2:
        raise SystemExit("At least two classes are required.")

    rng.shuffle(selected_images)

    X = []
    y = []

    print("\nExtracting image features...")

    for index, (image_path, label) in enumerate(selected_images, 1):
        try:
            with Image.open(image_path) as img:
                X.append(extract(img))
                y.append(label)
        except Exception as error:
            print(f"Could not read {image_path.name}: {error}")

        if index % 250 == 0:
            print(f"Processed {index}/{len(selected_images)} images")

    X = np.asarray(X, dtype=np.float32)
    y = np.asarray(y, dtype=np.int32)

    if len(X) == 0:
        raise SystemExit("No usable images were loaded.")

    unique, counts = np.unique(y, return_counts=True)

    if len(unique) != len(label_names) or np.min(counts) < 2:
        raise SystemExit("Some classes have too few readable images.")

    print(f"\nTotal usable images: {len(X)}")
    print(f"Total classes: {len(label_names)}")
    print(f"Feature dimensions: {X.shape[1]}")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=args.seed,
        stratify=y
    )

    print("\nPreparing ensemble...")

    estimators = [
        (
            "lr",
            LogisticRegression(
                max_iter=1200,
                solver="lbfgs",
                random_state=args.seed
            )
        ),
        (
            "rf",
            RandomForestClassifier(
                n_estimators=180,
                n_jobs=-1,
                random_state=args.seed
            )
        ),
        (
            "et",
            ExtraTreesClassifier(
                n_estimators=220,
                n_jobs=-1,
                random_state=args.seed
            )
        )
    ]

    ensemble = VotingClassifier(
        estimators=estimators,
        voting="soft",
        n_jobs=1
    )

    print("Training started. Please wait...")
    ensemble.fit(X_train, y_train)

    print("\nEvaluating model...")

    predictions = ensemble.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)

    report_text = classification_report(
        y_test,
        predictions,
        labels=np.arange(len(label_names)),
        target_names=label_names,
        zero_division=0
    )

    report_dict = classification_report(
        y_test,
        predictions,
        labels=np.arange(len(label_names)),
        target_names=label_names,
        output_dict=True,
        zero_division=0
    )

    print(f"\nValidation accuracy: {accuracy:.4f}")
    print("\nClassification report:")
    print(report_text)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY.parent.mkdir(parents=True, exist_ok=True)

    artifact = {
        "model": ensemble,
        "labels": label_names,
        "feature_type": "24x24 RGB + stats + hist",
        "accuracy": float(accuracy),
        "per_class": args.per_class,
        "images_used": len(X)
    }

    joblib.dump(artifact, OUT)

    summary = {
        "dataset": "PlantVillage",
        "classes": len(label_names),
        "labels": label_names,
        "images_used": len(X),
        "per_class_requested": args.per_class,
        "validation_accuracy": float(accuracy),
        "classification_report": report_dict,
        "ensemble": "Soft Voting"
    }

    SUMMARY.write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8"
    )

    print("\nTraining completed!")
    print(f"Model saved: {OUT}")
    print(f"Training report saved: {SUMMARY}")


if __name__ == "__main__":
    main()
