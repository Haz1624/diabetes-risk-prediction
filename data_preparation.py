"""Module 1: clean the raw data, remove duplicates, encode, and make a stratified train/test split."""
import pandas as pd
from sklearn.model_selection import train_test_split

import config


def load_raw(path=config.RAW_CSV) -> pd.DataFrame:
    return pd.read_csv(path)


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    """Return one row per unique patient with numeric 0/1 features and the target."""
    # 269 of 520 rows are exact duplicates. Removing them BEFORE splitting stops the same
    # patient appearing in both train and test (which inflates accuracy to ~99%).
    df = raw.drop_duplicates().reset_index(drop=True)
    out = pd.DataFrame({"age": df["Age"].astype(int), "male": (df["Gender"] == "Male").astype(int)})
    for raw_col, (clean_col, _) in config.SYMPTOMS.items():
        out[clean_col] = (df[raw_col] == "Yes").astype(int)
    out[config.TARGET] = (df["class"] == "Positive").astype(int)
    return out[config.FEATURES + [config.TARGET]]


def split(df: pd.DataFrame):
    return train_test_split(df, test_size=config.TEST_SIZE, stratify=df[config.TARGET],
                            random_state=config.RANDOM_STATE)


def main():
    config.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    raw = load_raw()
    df = clean(raw)
    train, test = split(df)
    train.to_csv(config.TRAIN_CSV, index=False)
    test.to_csv(config.TEST_CSV, index=False)
    print(f"raw rows {len(raw)} -> unique patients {len(df)} ({len(raw) - len(df)} duplicates removed)")
    print(f"train {len(train)} (positive rate {train[config.TARGET].mean():.2f}) | "
          f"test {len(test)} (positive rate {test[config.TARGET].mean():.2f})")


if __name__ == "__main__":
    main()
