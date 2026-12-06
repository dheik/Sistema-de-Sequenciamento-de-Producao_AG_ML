import os
import json
import joblib
import pandas as pd

class AtrasoPredictor:
    """
    Singleton que carrega o modelo treinado uma única vez e expõe método de predição.
    Usado pelo Algoritmo Genético para avaliar risco de cada aeronave.
    """
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(AtrasoPredictor, cls).__new__(cls)
            cls._instance._inicializado = False
        return cls._instance

    def __init__(self, model_path: str = "ml/model_artifacts/random_forest_model.pkl", meta_path: str = "ml/model_artifacts/model_metadata.json"):
        if self._inicializado:
            return
            
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Modelo não encontrado em {model_path}. Treine o modelo primeiro.")
        if not os.path.exists(meta_path):
            raise FileNotFoundError(f"Metadados não encontrados em {meta_path}. Treine o modelo primeiro.")
            
        self.model = joblib.load(model_path)
        
        with open(meta_path, 'r') as f:
            meta = json.load(f)
            self.feature_names = meta.get("feature_names", [])
            
        self._inicializado = True
        
    def _prepare_features(self, features: dict) -> list:
        # Garante a ordem exata das colunas que foram usadas no treino
        return [features.get(f, 0) for f in self.feature_names]

    def predict_risco(self, features: dict) -> float:
        """
        Recebe um dicionário de features de UMA aeronave.
        Retorna r̂ ∈ [0, 1]: probabilidade de atraso.
        Usa predict_proba[:, 1] do RandomForestClassifier.
        """
        X_array = [self._prepare_features(features)]
        df = pd.DataFrame(X_array, columns=self.feature_names)
        proba = self.model.predict_proba(df)
        return float(proba[0, 1])

    def predict_risco_batch(self, features_list: list[dict]) -> list[float]:
        """
        Recebe lista de dicionários de features de MÚLTIPLAS aeronaves.
        Retorna lista de r̂ ∈ [0, 1].
        Mais eficiente que chamar predict_risco em loop.
        """
        if not features_list:
            return []
            
        X_array = [self._prepare_features(f) for f in features_list]
        df = pd.DataFrame(X_array, columns=self.feature_names)
        probas = self.model.predict_proba(df)
        return [float(p) for p in probas[:, 1]]
