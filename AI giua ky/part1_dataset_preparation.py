import os
from torchvision import datasets, transforms

# ====== 1. Define dataset paths ======
train_dir = "../dataset/train"
val_dir = "../dataset/val"
test_dir = "../dataset/test"

# ====== 2. Define transform (convert image to tensor) ======
transform = transforms.Compose([
    transforms.ToTensor()
])

# ====== 3. Load datasets ======
train_dataset = datasets.ImageFolder(root=train_dir, transform=transform)
val_dataset = datasets.ImageFolder(root=val_dir, transform=transform)
test_dataset = datasets.ImageFolder(root=test_dir, transform=transform)

# ====== 4. Count samples ======
num_train = len(train_dataset)
num_val = len(val_dataset)
num_test = len(test_dataset)

total_samples = num_train + num_val + num_test

# ====== 5. Get number of classes ======
num_classes = len(train_dataset.classes)

# ====== 6. Get number of features ======
# Take one sample image
sample_image, _ = train_dataset[0]

# Shape: (C, H, W)
channels, height, width = sample_image.shape
num_features = channels * height * width

# ====== 7. Print results ======
print("===== DATASET INFORMATION =====")
print(f"Training samples: {num_train}")
print(f"Validation samples: {num_val}")
print(f"Testing samples: {num_test}")
print(f"Total samples: {total_samples}")
print(f"Number of classes: {num_classes}")
print(f"Image size: {channels} x {height} x {width}")
print(f"Number of features per image: {num_features}")

sample_image, _ = train_dataset[0]
print(sample_image.shape)
