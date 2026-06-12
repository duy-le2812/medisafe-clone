import os
import numpy as np
import cv2
from skimage.feature import hog
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score
from sklearn.preprocessing import StandardScaler

# --------- Đường dẫn ---------
train_path = "../dataset/train"
test_path = "../dataset/test"

# --------- Hàm load dữ liệu ---------
def load_dataset(path):
    features = []
    labels = []

    for label in os.listdir(path):
        class_path = os.path.join(path, label)

        for img_name in os.listdir(class_path):
            img_path = os.path.join(class_path, img_name)

            # đọc ảnh grayscale
            img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
            img = cv2.resize(img, (100, 100))

            # trích xuất HOG feature
            hog_feature = hog(
                img,
                orientations=9,
                pixels_per_cell=(8, 8),
                cells_per_block=(2, 2),
                block_norm='L2-Hys'
            )

            features.append(hog_feature)
            labels.append(int(label))

    return np.array(features), np.array(labels)

print("Loading training data...")
X_train, y_train = load_dataset(train_path)

print("Loading testing data...")
X_test, y_test = load_dataset(test_path)

print("Feature shape:", X_train.shape)

# --------- Chuẩn hóa dữ liệu ---------
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# --------- Huấn luyện SVM ---------
model = SVC(kernel='linear')
model.fit(X_train, y_train)

# --------- Đánh giá ---------
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print("Test Accuracy:", accuracy)
