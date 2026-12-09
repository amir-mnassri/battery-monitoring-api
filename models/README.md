# Modèles ML

Les fichiers `.pkl` ne sont pas versionnés dans ce dépôt.
Placez ici, pour activer les routes de prédiction et d'anomalies :

- `soh_model_xgboost.pkl` : XGBoost, prédiction du State of Health
- `anomaly_detector.pkl` : Isolation Forest, détection d'anomalies
- `feature_columns.pkl` : liste ordonnée des features attendues

Sans ces fichiers, l'API démarre et les routes de données et d'authentification fonctionnent ; seules `predict-soh` et `anomalies` renvoient une erreur explicite.
