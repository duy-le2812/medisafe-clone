import pandas as pd
import re
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, classification_report
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix, f1_score
import matplotlib.pyplot as plt
from sklearn.metrics import f1_score

# 1. Đọc và làm sạch dữ liệu
df = pd.read_csv('emails.csv')

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', '', text)
    return text

df['cleaned_text'] = df['text'].apply(clean_text)

X = df['cleaned_text']
y = df['spam']

# 2. Chia tập dữ liệu
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# 3. Vector hóa văn bản
vectorizer = TfidfVectorizer(max_features=3000)
X_train_vec = vectorizer.fit_transform(X_train).toarray()
X_test_vec = vectorizer.transform(X_test).toarray()

# 4. Huấn luyện Naive Bayes
nb_model = MultinomialNB()
nb_model.fit(X_train_vec, y_train)

# 5. Dự đoán và In kết quả
nb_pred = nb_model.predict(X_test_vec)
print("ĐỘ CHÍNH XÁC CỦA NAIVE BAYES:", accuracy_score(y_test, nb_pred))
print("\nBÁO CÁO CHI TIẾT (Classification Report):")
print(classification_report(y_test, nb_pred, target_names=['Không Spam (Ham)', 'Spam']))

#  VẼ CONFUSION MATRIX CHO NAIVE BAYES
cm_nb = confusion_matrix(y_test, nb_pred)
plt.figure(figsize=(6, 4))
sns.heatmap(cm_nb, annot=True, fmt='d', cmap='Blues',
            xticklabels=['Not Spam', 'Spam'], yticklabels=['Not Spam', 'Spam'])
plt.title('Confusion Matrix - Naive Bayes')
plt.xlabel('Predicted Label')
plt.ylabel('True Label')
plt.savefig('confusion_matrix_nb.png') # Lưu ảnh để cho vào Word
plt.show()

# VÒNG LẶP THAY ĐỔI ALPHA
alphas = [0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
f1_scores = []

for a in alphas:
    model = MultinomialNB(alpha=a)
    model.fit(X_train_vec, y_train)
    pred = model.predict(X_test_vec)
    f1 = f1_score(y_test, pred)
    f1_scores.append(f1)
    print(f"Alpha = {a} -> F1-Score = {f1:.4f}")

# Vẽ biểu đồ thay đổi Alpha
plt.figure(figsize=(8, 5))
plt.plot(alphas, f1_scores, marker='o', linestyle='-', color='red')
plt.title('Sự thay đổi của F1-Score khi thay đổi tham số Alpha')
plt.xlabel('Alpha Value')
plt.ylabel('F1-Score')
plt.grid(True)
plt.savefig('alpha_tuning_nb.png')
plt.show()

print("\n--- BẮT ĐẦU THỬ NGHIỆM THAY ĐỔI ALPHA ---")

# Danh sách các giá trị Alpha cần thử nghiệm
alphas = [0.01, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
f1_scores = []

for a in alphas:
    # Khởi tạo mô hình với từng giá trị alpha
    model_tuning = MultinomialNB(alpha=a)
    model_tuning.fit(X_train_vec, y_train)

    # Dự đoán trên tập test
    pred_tuning = model_tuning.predict(X_test_vec)

    # Tính F1-score
    f1 = f1_score(y_test, pred_tuning, average='weighted')
    f1_scores.append(f1)

    print(f"Alpha = {a:5.2f} -> F1-Score = {f1:.5f}")

# Vẽ biểu đồ trực quan hóa
plt.figure(figsize=(8, 5))
plt.plot(alphas, f1_scores, marker='o', linestyle='-', color='red', linewidth=2)

plt.title('Sự thay đổi của F1-Score khi thay đổi tham số Alpha (Naive Bayes)', fontsize=12)
plt.xlabel('Giá trị Alpha (α)', fontsize=11)
plt.ylabel('F1-Score (Weighted)', fontsize=11)
plt.grid(True, linestyle='--', alpha=0.7)

plt.savefig('alpha_tuning_nb.png', dpi=300, bbox_inches='tight')
plt.show()

print("\n>> Đã lưu biểu đồ thành công vào file 'alpha_tuning_nb.png'!")