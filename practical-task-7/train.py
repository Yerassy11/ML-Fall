from pathlib import Path

import joblib
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

MODEL_PATH = Path(__file__).resolve().parent / 'model.joblib'


def train():
    iris = load_iris()
    X_train, X_test, y_train, y_test = train_test_split(
        iris.data, iris.target, test_size=0.2, random_state=42,
        stratify=iris.target,
    )
    model = Pipeline([
        ('scaler', StandardScaler()),
        ('classifier', LogisticRegression(max_iter=1000, random_state=42)),
    ])
    model.fit(X_train, y_train)
    accuracy = accuracy_score(y_test, model.predict(X_test))
    print(f'Train samples: {len(X_train)}; Test samples: {len(X_test)}')
    print(f'Test accuracy: {accuracy:.4f}')
    joblib.dump({'pipeline': model, 'target_names': iris.target_names.tolist()}, MODEL_PATH)
    print(f'Model saved: {MODEL_PATH.name}')


if __name__ == '__main__':
    train()
