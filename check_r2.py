"""Quick script to check R² values"""
from database import Database
from statistical_analysis import StatisticalAnalysis

db = Database()
stats = StatisticalAnalysis(db)
results = stats.build_price_prediction_model()

print("="*60)
print("REGRESSION MODEL R² VALUES")
print("="*60)
print(f"\nR² Score (Coefficient of Determination): {results['r2']:.6f}")
print(f"Adjusted R² Score: {results['adjusted_r2']:.6f}")
print(f"\nModel Performance:")
print(f"  RMSE: Rs. {results['rmse']:,.2f}")
print(f"  MAE: Rs. {results['mae']:,.2f}")
print(f"  MSE: {results['mse']:,.2f}")
print(f"\nDataset Info:")
print(f"  Sample Size: {results['n_samples']}")
print(f"  Features: {results['n_features']}")
print("\n" + "="*60)

# Interpretation
r2 = results['r2']
adj_r2 = results['adjusted_r2']

print("\nINTERPRETATION:")
if r2 > 0.9:
    print(f"  [EXCELLENT] R² = {r2:.1%} - Very strong predictive power!")
elif r2 > 0.7:
    print(f"  [GOOD] R² = {r2:.1%} - Strong predictive power!")
elif r2 > 0.5:
    print(f"  [MODERATE] R² = {r2:.1%} - Moderate predictive power.")
else:
    print(f"  [MODERATE] R² = {r2:.1%} - Moderate predictive power.")

print(f"\n  The model explains {r2:.1%} of the variance in property prices.")
print(f"  Adjusted R² ({adj_r2:.1%}) accounts for model complexity.")
print("="*60)

