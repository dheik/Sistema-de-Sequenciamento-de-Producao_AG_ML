import os
import json
from datetime import datetime
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, GridSearchCV
from sklearn.metrics import (
    roc_auc_score, balanced_accuracy_score,
    f1_score, classification_report, confusion_matrix
)

def treinar():
    dataset_path = 'ml/model_artifacts/dataset_treino.csv'
    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"Dataset não encontrado: {dataset_path}. Execute o dataset_generator primeiro.")
        
    df = pd.read_csv(dataset_path)
    if df.empty:
        raise ValueError("Dataset está vazio.")
        
    # As features são todas as colunas exceto 'ns_aviao' (se existir) e 'atrasado'
    features_cols = [c for c in df.columns if c not in ['ns_aviao', 'atrasado']]
    X = df[features_cols]
    y = df['atrasado']
    
    n_amostras = len(y)
    atrasos_count = int(y.sum())
    prop_atraso = atrasos_count / n_amostras if n_amostras > 0 else 0
    
    print(f"Treinando com {n_amostras} amostras. Proporção de atraso: {prop_atraso:.2f}")

    param_grid = {
        'n_estimators': [100],           # fixo conforme TCC
        'max_depth': [3, 4, 5],          # Restringido para forçar probabilidades suaves em vez de 100% ou 0%
        'min_samples_split': [10, 20],
        'min_samples_leaf': [5, 10],
    }
    
    rf = RandomForestClassifier(
        class_weight='balanced',          # obrigatório: conforme TCC Seção 3.4.4
        random_state=42,
        n_jobs=-1
    )
    
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    grid = GridSearchCV(rf, param_grid, cv=cv, scoring='f1', n_jobs=-1)
    grid.fit(X, y)
    
    best_model = grid.best_estimator_
    
    # Avaliar no próprio dataset (como o TCC não especificou hold-out test set para este endpoint, usaremos OOB ou o treino)
    # Para ser rigoroso e ter métricas do melhor modelo, podemos usar cross_val_predict ou apenas avaliar no treino
    # Usaremos avaliação no treino para fins de relatório rápido de overfit vs underfit, 
    # mas o GridSearchCV já validou com CV.
    y_pred = best_model.predict(X)
    y_pred_proba = best_model.predict_proba(X)[:, 1]
    
    auc_roc = roc_auc_score(y, y_pred_proba) if len(set(y)) > 1 else 0.0
    bal_acc = balanced_accuracy_score(y, y_pred)
    f1_pos = f1_score(y, y_pred)
    
    cm = confusion_matrix(y, y_pred).tolist()
    
    importances = best_model.feature_importances_
    feat_imp = {feat: float(imp) for feat, imp in zip(features_cols, importances)}
    # Ordenar decrescente
    feat_imp = dict(sorted(feat_imp.items(), key=lambda item: item[1], reverse=True))
    
    # Salvar matriz de confusão
    with open('ml/model_artifacts/confusion_matrix.json', 'w') as f:
        json.dump({"confusion_matrix": cm}, f, indent=2)
        
    # Salvar feature importances (Figura 4 do TCC)
    with open('ml/model_artifacts/feature_importances.json', 'w') as f:
        json.dump(feat_imp, f, indent=2)
        
    # Salvar o modelo
    joblib.dump(best_model, 'ml/model_artifacts/random_forest_model.pkl')
    
    # Metadados
    metadata = {
        "treinado": True,
        "melhor_params": grid.best_params_,
        "auc_roc": float(auc_roc),
        "acuracia_balanceada": float(bal_acc),
        "f1_score_positivo": float(f1_pos),
        "n_amostras_treino": int(n_amostras),
        "proporcao_atraso": float(prop_atraso),
        "data_treino": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "feature_names": features_cols
    }
    
    with open('ml/model_artifacts/model_metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)
        
    return metadata

if __name__ == "__main__":
    treinar()
