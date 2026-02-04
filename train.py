import pandas as pd
import numpy as np
import pickle
import os
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Embedding, LSTM, Dense, Dropout, Bidirectional
from sklearn.model_selection import train_test_split

# --- CONFIG ---
VOCAB_SIZE = 10000
MAX_LENGTH = 250
EMBEDDING_DIM = 100

print("1. Loading Data...")
# Check for file in current dir or archive
if os.path.exists('fake_news_dataset.csv'):
    df = pd.read_csv('fake_news_dataset.csv')
elif os.path.exists('archive/fake_news_dataset.csv'):
    df = pd.read_csv('archive/fake_news_dataset.csv')
else:
    print("Error: csv file not found. Please put 'fake_news_dataset.csv' in this folder.")
    exit()

# Preprocessing
df['content'] = df['title'].fillna('') + " " + df['text'].fillna('')

# IMPORTANT: Mapping labels (Fake = 1, Real = 0)
label_map = {'fake': 1, 'real': 0}
df['label_num'] = df['label'].map(label_map)

# Tokenizer
tokenizer = Tokenizer(num_words=VOCAB_SIZE, oov_token="<OOV>")
tokenizer.fit_on_texts(df['content'].values)

with open('tokenizer.pickle', 'wb') as handle:
    pickle.dump(tokenizer, handle, protocol=pickle.HIGHEST_PROTOCOL)

# Sequences
sequences = tokenizer.texts_to_sequences(df['content'].values)
padded = pad_sequences(sequences, maxlen=MAX_LENGTH, padding='post', truncating='post')

X_train, X_test, y_train, y_test = train_test_split(padded, df['label_num'].values, test_size=0.2)

# Model
print("2. Training Model...")
model = Sequential([
    Embedding(VOCAB_SIZE, EMBEDDING_DIM, input_length=MAX_LENGTH),
    Bidirectional(LSTM(64)),
    Dense(64, activation='relu'),
    Dense(1, activation='sigmoid')
])

model.compile(loss='binary_crossentropy', optimizer='adam', metrics=['accuracy'])
model.fit(X_train, y_train, epochs=3, batch_size=64)

model.save('fake_news_model.h5')
print("✅ DONE! Model and Tokenizer saved.")