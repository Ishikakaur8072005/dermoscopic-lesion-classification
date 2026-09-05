# src/dataset.py
# Handles all data loading, preprocessing and transforms

import os
import pandas as pd
import numpy as np
from PIL import Image
from pathlib import Path
import torch
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from sklearn.model_selection import train_test_split
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import (
    IMAGE_SIZE, BATCH_SIZE, NORMALIZE_MEAN, NORMALIZE_STD,
    TRAIN_SPLIT, VAL_SPLIT, TEST_SPLIT, RANDOM_SEED, CLASS_NAMES,
    OVERSAMPLE_MINORITY
)


class SkinLesionDataset(Dataset):
    """
    Custom PyTorch Dataset for HAM10000 skin lesion images.
    Loads images on the fly from disk — memory efficient.
    """

    def __init__(self, dataframe, image_paths: dict, transform=None):
        self.df = dataframe.reset_index(drop=True)
        self.image_paths = image_paths
        self.transform = transform

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img_path = self.image_paths.get(row['image_id'])
        if img_path is None:
            raise FileNotFoundError(f"Image ID '{row['image_id']}' not found in provided image directories.")
        img = Image.open(img_path).convert('RGB')

        if self.transform:
            img = self.transform(img)

        label = row['label']
        return img, label


def get_transforms(is_training: bool = True):
    """
    Returns image transforms.
    Training: includes augmentation (flips, rotation, colour jitter)
    Val/Test: only resize and normalize — no augmentation
    """
    if is_training:
        return transforms.Compose([
            transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
            transforms.RandomHorizontalFlip(),
            transforms.RandomVerticalFlip(),
            transforms.RandomRotation(20),
            transforms.ColorJitter(
                brightness=0.2, contrast=0.2, saturation=0.2
            ),
            transforms.ToTensor(),
            transforms.Normalize(NORMALIZE_MEAN, NORMALIZE_STD)
        ])
    else:
        return transforms.Compose([
            transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
            transforms.ToTensor(),
            transforms.Normalize(NORMALIZE_MEAN, NORMALIZE_STD)
        ])


def build_image_paths(image_dirs: list) -> dict:
    """
    Scans image directories and returns a dict:
    { image_id : full_path_to_image }
    """
    image_paths = {}
    for directory in image_dirs:
        if not os.path.exists(directory):
            continue
        for fname in os.listdir(directory):
            if fname.lower().endswith(('.jpg', '.jpeg', '.png')):
                img_id = os.path.splitext(fname)[0]
                image_paths[img_id] = os.path.join(directory, fname)
    return image_paths


def get_dataloaders(metadata_path: str, image_dirs: list):
    """
    Main function — call this to get train, val, test dataloaders.
    Returns: train_loader, val_loader, test_loader, class_weights
    """
    from sklearn.preprocessing import LabelEncoder
    from sklearn.utils.class_weight import compute_class_weight

    # Load metadata
    df = pd.read_csv(metadata_path)

    # Encode string labels to integers
    le = LabelEncoder()
    le.classes_ = np.array(CLASS_NAMES)
    df['label'] = le.transform(df['dx'])

    # Build image path lookup
    image_paths = build_image_paths(image_dirs)

    # Split into train / val / test
    train_df, temp_df = train_test_split(
        df, test_size=(1 - TRAIN_SPLIT),
        random_state=RANDOM_SEED, stratify=df['label']
    )
    val_df, test_df = train_test_split(
        temp_df, test_size=(TEST_SPLIT / (VAL_SPLIT + TEST_SPLIT)),
        random_state=RANDOM_SEED, stratify=temp_df['label']
    )

    # Create datasets
    train_dataset = SkinLesionDataset(train_df, image_paths, get_transforms(True))
    val_dataset   = SkinLesionDataset(val_df,   image_paths, get_transforms(False))
    test_dataset  = SkinLesionDataset(test_df,  image_paths, get_transforms(False))

    # Compute class weights for imbalanced training (used by the loss fn)
    class_weights = compute_class_weight(
        class_weight='balanced',
        classes=np.arange(len(CLASS_NAMES)),
        y=train_df['label']
    )

    # Create dataloaders
    if OVERSAMPLE_MINORITY:
        # WeightedRandomSampler oversamples rare classes (mel, df, vasc, akiec)
        # so the model sees more *augmented variety* of them per epoch —
        # complements the loss-level class weighting, doesn't replace it.
        sample_weights = train_df['label'].map(
            lambda lbl: class_weights[lbl]
        ).values
        sampler = torch.utils.data.WeightedRandomSampler(
            weights=sample_weights,
            num_samples=len(sample_weights),
            replacement=True
        )
        train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, sampler=sampler, num_workers=2)
    else:
        train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True, num_workers=2)

    val_loader   = DataLoader(val_dataset,   batch_size=BATCH_SIZE, shuffle=False, num_workers=2)
    test_loader  = DataLoader(test_dataset,  batch_size=BATCH_SIZE, shuffle=False, num_workers=2)

    print(f"Train: {len(train_df)} | Val: {len(val_df)} | Test: {len(test_df)}")
    return train_loader, val_loader, test_loader, class_weights, test_dataset, le


if __name__ == "__main__":
    print("Dataset module loaded successfully")