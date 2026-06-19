mport
pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Embedding, LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping

print("1. ĐANG TẢI DỮ LIỆU...")
df = pd.read_csv('emails.csv')
X = df['text'].values
y = df['spam'].values

print("2. TIỀN XỬ LÝ DỮ LIỆU (PREPROCESSING)...")
vocab_size = 10000
max_length = 200

tokenizer = Tokenizer(num_words=vocab_size, oov_token="<OOV>")
tokenizer.fit_on_texts(X)
X_seq = tokenizer.texts_to_sequences(X)

X_padded = pad_sequences(X_seq, maxlen=max_length, padding='post', truncating='post')

X_train, X_test, y_train, y_test = train_test_split(X_padded, y, test_size=0.2, random_state=42)

print("3. XÂY DỰNG MÔ HÌNH (MODEL ARCHITECTURE)...")
model = Sequential([
    # 1. Lớp Embedding
    Embedding(vocab_size, 64, input_length=max_length),

    # 2. Lớp LSTM
    LSTM(64, return_sequences=False),

    # 3. Lớp Dropout
    Dropout(0.5),

    # 4. Lớp Ẩn
    Dense(32, activation='relu'),
    Dropout(0.5),

    # 5. Lớp Đầu ra
    Dense(1, activation='sigmoid')
])

# Biên dịch mô hình
model.compile(loss='binary_crossentropy', optimizer='adam', metrics=['accuracy'])
model.summary()

print("4. HUẤN LUYỆN MÔ HÌNH (TRAINING)...")
# Early Stopping
early_stop = EarlyStopping(monitor='val_loss', patience=3, restore_best_weights=True)

# Bắt đầu train theo từng mini-batch
history = model.fit(
    X_train, y_train,
    epochs=10,
    batch_size=32,
    validation_split=0.2,
    callbacks=[early_stop]
)

print("5. ĐÁNH GIÁ MÔ HÌNH (EVALUATION)...")
# Dự đoán trên tập Test
y_pred_prob = model.predict(X_test)
y_pred = (y_pred_prob > 0.5).astype(int)  # Ngưỡng 0.5: >0.5 là Spam


print("\n--- Báo Cáo Phân Loại (Classification Report) ---")
print(classification_report(y_test, y_pred, target_names=['Not Spam', 'Spam']))

# Vẽ biểu đồ Loss và Accuracy
plt.figure(figsize=(12, 5))

# Biểu đồ Accuracy
plt.subplot(1, 2, 1)
plt.plot(history.history['accuracy'], label='Train Accuracy')
plt.plot(history.history['val_accuracy'], label='Validation Accuracy')
plt.title('Độ Chính Xác Của Mô Hình')
plt.xlabel('Vòng lặp (Epoch)')
plt.ylabel('Accuracy')
plt.legend()

# Biểu đồ Loss
plt.subplot(1, 2, 2)
plt.plot(history.history['loss'], label='Train Loss')
plt.plot(history.history['val_loss'], label='Validation Loss')
plt.title('Hàm Mất Mát (Loss Function)')
plt.xlabel('Vòng lặp (Epoch)')
plt.ylabel('Loss')
plt.legend()

plt.tight_layout()
plt.savefig('danh_gia_hieu_suat.png')
print("Đã lưu biểu đồ đánh giá vào file 'danh_gia_hieu_suat.png'")