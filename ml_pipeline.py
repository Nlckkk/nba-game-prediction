import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, confusion_matrix, classification_report, roc_curve, auc)
import warnings
warnings.filterwarnings('ignore')

sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)

print("="*80)
print("NBA GAME OUTCOME PREDICTION - MACHINE LEARNING PROJECT")
print("="*80)
print()

print("1. LOADING AND EXPLORING DATA")
print("-" * 80)

df = pd.read_csv('nba_games_dataset.csv')

print(f"Dataset shape: {df.shape}")
print(f"Number of samples: {df.shape[0]}")
print(f"Number of features: {df.shape[1] - 1}")
print()

print("Dataset Info:")
print(df.info())
print()

print("Statistical Summary:")
print(df.describe())
print()

print("Missing Values:")
print(df.isnull().sum())
print()

print("Target Variable Distribution:")
print(df['home_win'].value_counts())
print(f"Home Win Rate: {df['home_win'].mean():.2%}")
print()

print("\n2. CREATING VISUALIZATIONS")
print("-" * 80)

import os
os.makedirs('plots', exist_ok=True)

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

axes[0].pie(df['home_win'].value_counts(), labels=['Home Win', 'Away Win'],
            autopct='%1.1f%%', startangle=90, colors=['#1f77b4', '#ff7f0e'])
axes[0].set_title('Game Outcome Distribution', fontsize=14, fontweight='bold')

df['home_win'].value_counts().plot(kind='bar', ax=axes[1], color=['#1f77b4', '#ff7f0e'])
axes[1].set_title('Game Outcomes Count', fontsize=14, fontweight='bold')
axes[1].set_xlabel('Outcome (0=Away Win, 1=Home Win)', fontsize=12)
axes[1].set_ylabel('Number of Games', fontsize=12)
axes[1].set_xticklabels(['Away Win', 'Home Win'], rotation=0)

plt.tight_layout()
plt.savefig('plots/01_target_distribution.png', dpi=300, bbox_inches='tight')
print("✓ Saved: plots/01_target_distribution.png")
plt.close()

numeric_features = ['home_ppg', 'home_fg_pct', 'home_3p_pct', 'home_rebounds',
                     'home_assists', 'home_turnovers']
fig, axes = plt.subplots(2, 3, figsize=(15, 10))
axes = axes.ravel()

for idx, feature in enumerate(numeric_features):
    axes[idx].hist(df[feature], bins=30, color='steelblue', edgecolor='black', alpha=0.7)
    axes[idx].set_title(f'{feature.replace("_", " ").title()}', fontsize=12, fontweight='bold')
    axes[idx].set_xlabel('Value', fontsize=10)
    axes[idx].set_ylabel('Frequency', fontsize=10)
    axes[idx].grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('plots/02_feature_distributions.png', dpi=300, bbox_inches='tight')
print("✓ Saved: plots/02_feature_distributions.png")
plt.close()

numerical_cols = df.select_dtypes(include=[np.number]).columns
corr_matrix = df[numerical_cols].corr()

plt.figure(figsize=(14, 12))
sns.heatmap(corr_matrix, annot=False, cmap='coolwarm', center=0,
            square=True, linewidths=0.5, cbar_kws={"shrink": 0.8})
plt.title('Feature Correlation Heatmap', fontsize=16, fontweight='bold', pad=20)
plt.tight_layout()
plt.savefig('plots/03_correlation_heatmap.png', dpi=300, bbox_inches='tight')
print("✓ Saved: plots/03_correlation_heatmap.png")
plt.close()

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

axes[0, 0].boxplot([df[df['home_win']==1]['home_ppg'], df[df['home_win']==0]['home_ppg']],
                    labels=['Home Win', 'Away Win'], patch_artist=True)
axes[0, 0].set_title('Home Points Per Game by Outcome', fontsize=12, fontweight='bold')
axes[0, 0].set_ylabel('Points Per Game', fontsize=10)
axes[0, 0].grid(axis='y', alpha=0.3)

axes[0, 1].boxplot([df[df['home_win']==1]['home_fg_pct'], df[df['home_win']==0]['home_fg_pct']],
                    labels=['Home Win', 'Away Win'], patch_artist=True)
axes[0, 1].set_title('Home Field Goal % by Outcome', fontsize=12, fontweight='bold')
axes[0, 1].set_ylabel('Field Goal %', fontsize=10)
axes[0, 1].grid(axis='y', alpha=0.3)

axes[1, 0].boxplot([df[df['home_win']==1]['home_rebounds'], df[df['home_win']==0]['home_rebounds']],
                    labels=['Home Win', 'Away Win'], patch_artist=True)
axes[1, 0].set_title('Home Rebounds by Outcome', fontsize=12, fontweight='bold')
axes[1, 0].set_ylabel('Rebounds Per Game', fontsize=10)
axes[1, 0].grid(axis='y', alpha=0.3)

axes[1, 1].boxplot([df[df['home_win']==1]['home_recent_form'], df[df['home_win']==0]['home_recent_form']],
                    labels=['Home Win', 'Away Win'], patch_artist=True)
axes[1, 1].set_title('Home Recent Form by Outcome', fontsize=12, fontweight='bold')
axes[1, 1].set_ylabel('Recent Win Rate', fontsize=10)
axes[1, 1].grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('plots/04_outcome_by_stats.png', dpi=300, bbox_inches='tight')
print("✓ Saved: plots/04_outcome_by_stats.png")
plt.close()

print()

print("\n3. DATA PREPROCESSING")
print("-" * 80)

X = df.drop(['home_win', 'home_team', 'away_team'], axis=1)
y = df['home_win']

print(f"Features shape: {X.shape}")
print(f"Target shape: {y.shape}")
print()

print("Feature data types:")
print(X.dtypes)
print()

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

print(f"Training set size: {X_train.shape[0]} samples")
print(f"Test set size: {X_test.shape[0]} samples")
print()

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print("✓ Features scaled using StandardScaler")
print()

print("\n4. MODEL TRAINING AND EVALUATION")
print("-" * 80)

results = {}

print("\n--- MODEL 1: LOGISTIC REGRESSION ---")
print()

lr_model = LogisticRegression(random_state=42, max_iter=1000)
lr_model.fit(X_train_scaled, y_train)

y_pred_lr = lr_model.predict(X_test_scaled)
y_pred_proba_lr = lr_model.predict_proba(X_test_scaled)[:, 1]

lr_accuracy = accuracy_score(y_test, y_pred_lr)
lr_precision = precision_score(y_test, y_pred_lr)
lr_recall = recall_score(y_test, y_pred_lr)
lr_f1 = f1_score(y_test, y_pred_lr)

print(f"Accuracy:  {lr_accuracy:.4f}")
print(f"Precision: {lr_precision:.4f}")
print(f"Recall:    {lr_recall:.4f}")
print(f"F1 Score:  {lr_f1:.4f}")
print()

print("Confusion Matrix:")
cm_lr = confusion_matrix(y_test, y_pred_lr)
print(cm_lr)
print()

cv_scores_lr = cross_val_score(lr_model, X_train_scaled, y_train, cv=5)
print(f"Cross-Validation Scores: {cv_scores_lr}")
print(f"CV Mean Accuracy: {cv_scores_lr.mean():.4f} (+/- {cv_scores_lr.std() * 2:.4f})")
print()

results['Logistic Regression'] = {
    'model': lr_model,
    'accuracy': lr_accuracy,
    'precision': lr_precision,
    'recall': lr_recall,
    'f1': lr_f1,
    'cv_scores': cv_scores_lr,
    'y_pred': y_pred_lr,
    'y_pred_proba': y_pred_proba_lr,
    'confusion_matrix': cm_lr
}

print("\n--- MODEL 2: RANDOM FOREST ---")
print()

rf_model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
rf_model.fit(X_train_scaled, y_train)

y_pred_rf = rf_model.predict(X_test_scaled)
y_pred_proba_rf = rf_model.predict_proba(X_test_scaled)[:, 1]

rf_accuracy = accuracy_score(y_test, y_pred_rf)
rf_precision = precision_score(y_test, y_pred_rf)
rf_recall = recall_score(y_test, y_pred_rf)
rf_f1 = f1_score(y_test, y_pred_rf)

print(f"Accuracy:  {rf_accuracy:.4f}")
print(f"Precision: {rf_precision:.4f}")
print(f"Recall:    {rf_recall:.4f}")
print(f"F1 Score:  {rf_f1:.4f}")
print()

print("Confusion Matrix:")
cm_rf = confusion_matrix(y_test, y_pred_rf)
print(cm_rf)
print()

cv_scores_rf = cross_val_score(rf_model, X_train_scaled, y_train, cv=5)
print(f"Cross-Validation Scores: {cv_scores_rf}")
print(f"CV Mean Accuracy: {cv_scores_rf.mean():.4f} (+/- {cv_scores_rf.std() * 2:.4f})")
print()

feature_importance = pd.DataFrame({
    'feature': X.columns,
    'importance': rf_model.feature_importances_
}).sort_values('importance', ascending=False)

print("Top 10 Most Important Features:")
print(feature_importance.head(10))
print()

results['Random Forest'] = {
    'model': rf_model,
    'accuracy': rf_accuracy,
    'precision': rf_precision,
    'recall': rf_recall,
    'f1': rf_f1,
    'cv_scores': cv_scores_rf,
    'y_pred': y_pred_rf,
    'y_pred_proba': y_pred_proba_rf,
    'confusion_matrix': cm_rf,
    'feature_importance': feature_importance
}

print("\n--- MODEL 3: GRADIENT BOOSTING (BONUS) ---")
print()

gb_model = GradientBoostingClassifier(n_estimators=100, random_state=42)
gb_model.fit(X_train_scaled, y_train)

y_pred_gb = gb_model.predict(X_test_scaled)
y_pred_proba_gb = gb_model.predict_proba(X_test_scaled)[:, 1]

gb_accuracy = accuracy_score(y_test, y_pred_gb)
gb_precision = precision_score(y_test, y_pred_gb)
gb_recall = recall_score(y_test, y_pred_gb)
gb_f1 = f1_score(y_test, y_pred_gb)

print(f"Accuracy:  {gb_accuracy:.4f}")
print(f"Precision: {gb_precision:.4f}")
print(f"Recall:    {gb_recall:.4f}")
print(f"F1 Score:  {gb_f1:.4f}")
print()

print("Confusion Matrix:")
cm_gb = confusion_matrix(y_test, y_pred_gb)
print(cm_gb)
print()

cv_scores_gb = cross_val_score(gb_model, X_train_scaled, y_train, cv=5)
print(f"Cross-Validation Scores: {cv_scores_gb}")
print(f"CV Mean Accuracy: {cv_scores_gb.mean():.4f} (+/- {cv_scores_gb.std() * 2:.4f})")
print()

results['Gradient Boosting'] = {
    'model': gb_model,
    'accuracy': gb_accuracy,
    'precision': gb_precision,
    'recall': gb_recall,
    'f1': gb_f1,
    'cv_scores': cv_scores_gb,
    'y_pred': y_pred_gb,
    'y_pred_proba': y_pred_proba_gb,
    'confusion_matrix': cm_gb
}

print("\n5. MODEL COMPARISON")
print("-" * 80)

comparison_df = pd.DataFrame({
    'Model': list(results.keys()),
    'Accuracy': [results[m]['accuracy'] for m in results.keys()],
    'Precision': [results[m]['precision'] for m in results.keys()],
    'Recall': [results[m]['recall'] for m in results.keys()],
    'F1 Score': [results[m]['f1'] for m in results.keys()],
    'CV Mean': [results[m]['cv_scores'].mean() for m in results.keys()]
})

print(comparison_df.to_string(index=False))
print()

best_model_name = comparison_df.loc[comparison_df['F1 Score'].idxmax(), 'Model']
print(f"Best Model: {best_model_name}")
print()

comparison_df.to_csv('model_comparison.csv', index=False)
print("✓ Saved: model_comparison.csv")
print()

print("\n6. CREATING RESULTS VISUALIZATIONS")
print("-" * 80)

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

metrics = ['Accuracy', 'Precision', 'Recall', 'F1 Score']
for idx, metric in enumerate(metrics):
    ax = axes[idx // 2, idx % 2]
    bars = ax.bar(comparison_df['Model'], comparison_df[metric],
                   color=['#1f77b4', '#ff7f0e', '#2ca02c'])
    ax.set_title(f'{metric} Comparison', fontsize=12, fontweight='bold')
    ax.set_ylabel(metric, fontsize=10)
    ax.set_ylim([0.5, 1.0])
    ax.grid(axis='y', alpha=0.3)

    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.3f}', ha='center', va='bottom', fontsize=9)

plt.tight_layout()
plt.savefig('plots/05_model_comparison.png', dpi=300, bbox_inches='tight')
print("✓ Saved: plots/05_model_comparison.png")
plt.close()

fig, axes = plt.subplots(1, 3, figsize=(16, 5))

for idx, model_name in enumerate(results.keys()):
    cm = results[model_name]['confusion_matrix']
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[idx],
                xticklabels=['Away Win', 'Home Win'],
                yticklabels=['Away Win', 'Home Win'])
    axes[idx].set_title(f'{model_name}\nConfusion Matrix', fontsize=12, fontweight='bold')
    axes[idx].set_ylabel('True Label', fontsize=10)
    axes[idx].set_xlabel('Predicted Label', fontsize=10)

plt.tight_layout()
plt.savefig('plots/06_confusion_matrices.png', dpi=300, bbox_inches='tight')
print("✓ Saved: plots/06_confusion_matrices.png")
plt.close()

plt.figure(figsize=(10, 8))

for model_name in results.keys():
    y_pred_proba = results[model_name]['y_pred_proba']
    fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
    roc_auc = auc(fpr, tpr)
    plt.plot(fpr, tpr, linewidth=2, label=f'{model_name} (AUC = {roc_auc:.3f})')

plt.plot([0, 1], [0, 1], 'k--', linewidth=2, label='Random Classifier')
plt.xlim([0.0, 1.0])
plt.ylim([0.0, 1.05])
plt.xlabel('False Positive Rate', fontsize=12)
plt.ylabel('True Positive Rate', fontsize=12)
plt.title('ROC Curve Comparison', fontsize=14, fontweight='bold')
plt.legend(loc="lower right", fontsize=10)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('plots/07_roc_curves.png', dpi=300, bbox_inches='tight')
print("✓ Saved: plots/07_roc_curves.png")
plt.close()

feature_imp = results['Random Forest']['feature_importance'].head(15)

plt.figure(figsize=(10, 8))
plt.barh(range(len(feature_imp)), feature_imp['importance'], color='steelblue')
plt.yticks(range(len(feature_imp)), feature_imp['feature'])
plt.xlabel('Importance Score', fontsize=12)
plt.title('Top 15 Most Important Features (Random Forest)', fontsize=14, fontweight='bold')
plt.gca().invert_yaxis()
plt.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig('plots/08_feature_importance.png', dpi=300, bbox_inches='tight')
print("✓ Saved: plots/08_feature_importance.png")
plt.close()

print()
print("="*80)
print("ANALYSIS COMPLETE!")
print("="*80)
print()
print(f"Total samples processed: {len(df)}")
print(f"Models trained: {len(results)}")
print(f"Best performing model: {best_model_name}")
print(f"Best F1 Score: {comparison_df['F1 Score'].max():.4f}")
print()
print("All visualizations saved to 'plots/' directory")
print("Model comparison saved to 'model_comparison.csv'")
