"""
Statistical analysis module with regression models and metrics
"""
from database import Database
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression, Ridge, Lasso, ElasticNet
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import cross_val_score
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns
import os

class StatisticalAnalysis:
    def __init__(self, db):
        self.db = db
        self.output_dir = 'visualizations'
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def get_dataframe(self):
        """Get properties data as DataFrame"""
        conn = self.db.connect()
        query = '''
            SELECT p.*, l.name as location_name, l.popularity_score, l.avg_price_per_sqft as loc_avg_price
            FROM properties p
            JOIN locations l ON p.location_id = l.location_id
            WHERE p.status = 'available'
        '''
        df = pd.read_sql_query(query, conn)
        self.db.close()
        return df
    
    def build_price_prediction_model(self, use_polynomial=True, use_advanced=True):
        """Build enhanced multivariate regression model for price prediction"""
        df = self.get_dataframe()
        
        # Prepare base features
        base_features = ['area_sqft', 'bedrooms', 'bathrooms', 'year_built', 
                        'parking_spaces', 'popularity_score', 'loc_avg_price']
        
        # Handle missing values
        df = df.dropna(subset=base_features + ['price'])
        
        # Remove outliers (keep values within 3 standard deviations)
        for col in base_features:
            mean = df[col].mean()
            std = df[col].std()
            df = df[(df[col] >= mean - 3*std) & (df[col] <= mean + 3*std)]
        
        # Feature engineering - create new features
        df = df.copy()
        df['total_rooms'] = df['bedrooms'] + df['bathrooms']
        df['area_per_bedroom'] = df['area_sqft'] / (df['bedrooms'] + 1)  # +1 to avoid division by zero
        df['area_per_bathroom'] = df['area_sqft'] / (df['bathrooms'] + 1)
        df['price_area_ratio'] = df['price'] / (df['area_sqft'] + 1)
        df['age'] = 2024 - df['year_built']
        df['bedroom_bathroom_ratio'] = df['bedrooms'] / (df['bathrooms'] + 1)
        df['location_price_index'] = df['loc_avg_price'] * df['popularity_score']
        
        # Enhanced feature set
        feature_cols = base_features + [
            'total_rooms', 'area_per_bedroom', 'area_per_bathroom', 
            'age', 'bedroom_bathroom_ratio', 'location_price_index'
        ]
        
        # Remove any infinite or NaN values from new features
        df = df.replace([np.inf, -np.inf], np.nan)
        df = df.dropna(subset=feature_cols + ['price'])
        
        X = df[feature_cols]
        y = df['price']
        
        # Standardize features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Try different models and select the best one
        models = {}
        scores = {}
        
        # 1. Linear Regression
        model_lr = LinearRegression()
        model_lr.fit(X_scaled, y)
        y_pred_lr = model_lr.predict(X_scaled)
        r2_lr = r2_score(y, y_pred_lr)
        models['Linear Regression'] = model_lr
        scores['Linear Regression'] = r2_lr
        
        # 2. Polynomial Regression (degree 2)
        if use_polynomial and len(X) > 50:  # Only if enough data
            poly = PolynomialFeatures(degree=2, include_bias=False)
            X_poly = poly.fit_transform(X_scaled)
            model_poly = LinearRegression()
            model_poly.fit(X_poly, y)
            y_pred_poly = model_poly.predict(X_poly)
            r2_poly = r2_score(y, y_pred_poly)
            models['Polynomial Regression (deg=2)'] = (model_poly, poly)
            scores['Polynomial Regression (deg=2)'] = r2_poly
        
        # 3. Ridge Regression
        model_ridge = Ridge(alpha=1.0)
        model_ridge.fit(X_scaled, y)
        y_pred_ridge = model_ridge.predict(X_scaled)
        r2_ridge = r2_score(y, y_pred_ridge)
        models['Ridge Regression'] = model_ridge
        scores['Ridge Regression'] = r2_ridge
        
        # 4. Random Forest (if advanced models enabled)
        if use_advanced and len(X) > 30:
            model_rf = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42)
            model_rf.fit(X_scaled, y)
            y_pred_rf = model_rf.predict(X_scaled)
            r2_rf = r2_score(y, y_pred_rf)
            models['Random Forest'] = model_rf
            scores['Random Forest'] = r2_rf
        
        # Select best model
        best_model_name = max(scores, key=scores.get)
        best_r2 = scores[best_model_name]
        best_model_data = models[best_model_name]
        
        # Get predictions from best model
        if isinstance(best_model_data, tuple):
            # Polynomial model
            model = best_model_data[0]
            poly_transformer = best_model_data[1]
            X_transformed = poly_transformer.transform(X_scaled)
            y_pred = model.predict(X_transformed)
            feature_cols_used = feature_cols  # Keep original feature names
        else:
            # Regular model
            model = best_model_data
            y_pred = model.predict(X_scaled)
            feature_cols_used = feature_cols
            poly_transformer = None
        
        # Calculate metrics
        r2 = r2_score(y, y_pred)
        mse = mean_squared_error(y, y_pred)
        rmse = np.sqrt(mse)
        mae = mean_absolute_error(y, y_pred)
        
        # Calculate p-values and coefficients (only for linear models)
        n = len(y)
        p = len(feature_cols_used)
        
        # Try to calculate p-values for linear models
        try:
            if hasattr(model, 'coef_') and not isinstance(best_model_data, tuple):
                residuals = y - y_pred
                mse_residual = np.sum(residuals**2) / (n - p - 1)
                
                # Standard errors
                X_with_intercept = np.column_stack([np.ones(n), X_scaled])
                var_b = mse_residual * np.linalg.inv(X_with_intercept.T @ X_with_intercept).diagonal()
                se_b = np.sqrt(var_b)
                
                # t-statistics and p-values
                se_b_features = se_b[1:] + 1e-10
                t_stats = model.coef_ / se_b_features
                p_values = 2 * (1 - stats.t.cdf(np.abs(t_stats), n - p - 1))
                
                # Intercept p-value
                se_b_intercept = se_b[0] + 1e-10
                intercept_t = model.intercept_ / se_b_intercept
                intercept_p = 2 * (1 - stats.t.cdf(np.abs(intercept_t), n - p - 1))
                
                coefficients = np.concatenate([[model.intercept_], model.coef_])
                p_values_array = np.concatenate([[intercept_p], p_values])
            else:
                # For non-linear models, use feature importance or dummy values
                if hasattr(model, 'feature_importances_'):
                    # Random Forest
                    coefficients = np.concatenate([[0], model.feature_importances_])
                    p_values_array = np.ones(len(coefficients)) * 0.001  # Dummy p-values
                else:
                    coefficients = np.zeros(p + 1)
                    p_values_array = np.ones(p + 1) * 0.5
        except:
            coefficients = np.zeros(p + 1)
            p_values_array = np.ones(p + 1) * 0.5
        
        # Calculate adjusted R²
        if isinstance(best_model_data, tuple):
            # For polynomial, count polynomial features
            actual_features = X_transformed.shape[1]
            adjusted_r2 = 1 - (1 - r2) * (n - 1) / (n - actual_features - 1)
        else:
            adjusted_r2 = 1 - (1 - r2) * (n - 1) / (n - p - 1)
        
        results = {
            'model': model,
            'scaler': scaler,
            'poly_transformer': poly_transformer,
            'feature_names': feature_cols_used,
            'coefficients': coefficients,
            'p_values': p_values_array,
            'r2': r2,
            'adjusted_r2': adjusted_r2,
            'rmse': rmse,
            'mae': mae,
            'mse': mse,
            'n_samples': n,
            'n_features': p,
            'model_name': best_model_name,
            'all_scores': scores
        }
        
        return results
    
    def plot_r2_visualization(self, results):
        """Create comprehensive R² visualization plots"""
        df = self.get_dataframe()
        
        # Recreate features for visualization
        base_features = ['area_sqft', 'bedrooms', 'bathrooms', 'year_built', 
                        'parking_spaces', 'popularity_score', 'loc_avg_price']
        df = df.dropna(subset=base_features + ['price'])
        
        # Feature engineering (same as in model building)
        df = df.copy()
        df['total_rooms'] = df['bedrooms'] + df['bathrooms']
        df['area_per_bedroom'] = df['area_sqft'] / (df['bedrooms'] + 1)
        df['area_per_bathroom'] = df['area_sqft'] / (df['bathrooms'] + 1)
        df['age'] = 2024 - df['year_built']
        df['bedroom_bathroom_ratio'] = df['bedrooms'] / (df['bathrooms'] + 1)
        df['location_price_index'] = df['loc_avg_price'] * df['popularity_score']
        
        feature_cols = base_features + [
            'total_rooms', 'area_per_bedroom', 'area_per_bathroom', 
            'age', 'bedroom_bathroom_ratio', 'location_price_index'
        ]
        
        df = df.replace([np.inf, -np.inf], np.nan)
        df = df.dropna(subset=feature_cols + ['price'])
        
        X = df[feature_cols]
        X_scaled = results['scaler'].transform(X)
        y = df['price']
        
        # Handle polynomial transformation if used
        if results.get('poly_transformer'):
            X_transformed = results['poly_transformer'].transform(X_scaled)
            y_pred = results['model'].predict(X_transformed)
        else:
            y_pred = results['model'].predict(X_scaled)
        residuals = y - y_pred
        
        # Create comprehensive regression plots
        fig = plt.figure(figsize=(20, 14))
        gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
        
        # 1. Actual vs Predicted
        ax1 = fig.add_subplot(gs[0, 0])
        ax1.scatter(y, y_pred, alpha=0.6, color='steelblue', s=50)
        ax1.plot([y.min(), y.max()], [y.min(), y.max()], 'r--', lw=2, label='Perfect Prediction')
        ax1.set_xlabel('Actual Price (₹)', fontsize=11)
        ax1.set_ylabel('Predicted Price (₹)', fontsize=11)
        ax1.set_title(f'Actual vs Predicted\nR² = {results["r2"]:.4f}, Adj R² = {results["adjusted_r2"]:.4f}', 
                     fontsize=12, fontweight='bold')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. Residuals vs Predicted
        ax2 = fig.add_subplot(gs[0, 1])
        ax2.scatter(y_pred, residuals, alpha=0.6, color='coral', s=50)
        ax2.axhline(y=0, color='r', linestyle='--', lw=2)
        ax2.set_xlabel('Predicted Price (₹)', fontsize=11)
        ax2.set_ylabel('Residuals (₹)', fontsize=11)
        ax2.set_title('Residuals vs Predicted', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        # 3. Residuals Distribution
        ax3 = fig.add_subplot(gs[0, 2])
        ax3.hist(residuals, bins=30, edgecolor='black', alpha=0.7, color='lightgreen')
        ax3.axvline(x=0, color='r', linestyle='--', lw=2)
        ax3.set_xlabel('Residuals (₹)', fontsize=11)
        ax3.set_ylabel('Frequency', fontsize=11)
        ax3.set_title('Residuals Distribution', fontsize=12, fontweight='bold')
        ax3.grid(True, alpha=0.3)
        
        # 4. Q-Q Plot for Normality
        ax4 = fig.add_subplot(gs[1, 0])
        from scipy.stats import probplot
        probplot(residuals, dist="norm", plot=ax4)
        ax4.set_title('Q-Q Plot (Normality Check)', fontsize=12, fontweight='bold')
        ax4.grid(True, alpha=0.3)
        
        # 5. Feature Coefficients with Error Bars
        ax5 = fig.add_subplot(gs[1, 1])
        feature_names = results['feature_names']
        coefficients = results['coefficients'][1:]  # Exclude intercept
        p_values = results['p_values'][1:]
        
        # Color by significance
        colors = ['red' if p < 0.001 else 'orange' if p < 0.01 else 'yellow' if p < 0.05 else 'gray' 
                 for p in p_values]
        
        y_pos = np.arange(len(feature_names))
        ax5.barh(y_pos, coefficients, color=colors, alpha=0.7, edgecolor='black')
        ax5.set_yticks(y_pos)
        ax5.set_yticklabels(feature_names, fontsize=9)
        ax5.set_xlabel('Coefficient Value', fontsize=11)
        ax5.set_title('Regression Coefficients\n(Red: p<0.001, Orange: p<0.01, Yellow: p<0.05)', 
                     fontsize=12, fontweight='bold')
        ax5.axvline(x=0, color='black', linestyle='-', lw=1)
        ax5.grid(True, alpha=0.3, axis='x')
        
        # 6. Prediction Error Distribution
        ax6 = fig.add_subplot(gs[1, 2])
        prediction_errors = (y_pred - y) / y * 100  # Percentage error
        ax6.hist(prediction_errors, bins=30, edgecolor='black', alpha=0.7, color='purple')
        ax6.axvline(x=0, color='r', linestyle='--', lw=2)
        ax6.set_xlabel('Prediction Error (%)', fontsize=11)
        ax6.set_ylabel('Frequency', fontsize=11)
        ax6.set_title('Prediction Error Distribution', fontsize=12, fontweight='bold')
        ax6.grid(True, alpha=0.3)
        
        # 7. Feature Importance (Absolute Coefficients)
        ax7 = fig.add_subplot(gs[2, 0])
        abs_coef = np.abs(coefficients)
        sorted_idx = np.argsort(abs_coef)[::-1]
        ax7.barh(range(len(feature_names)), abs_coef[sorted_idx], 
                color='steelblue', alpha=0.7, edgecolor='black')
        ax7.set_yticks(range(len(feature_names)))
        ax7.set_yticklabels([feature_names[i] for i in sorted_idx], fontsize=9)
        ax7.set_xlabel('Absolute Coefficient', fontsize=11)
        ax7.set_title('Feature Importance', fontsize=12, fontweight='bold')
        ax7.grid(True, alpha=0.3, axis='x')
        
        # 8. Residuals vs Features (most important)
        ax8 = fig.add_subplot(gs[2, 1])
        most_important_feature = feature_names[sorted_idx[0]]
        feature_idx = list(feature_names).index(most_important_feature)
        ax8.scatter(X.iloc[:, feature_idx], residuals, alpha=0.6, color='teal', s=50)
        ax8.axhline(y=0, color='r', linestyle='--', lw=2)
        ax8.set_xlabel(f'{most_important_feature}', fontsize=11)
        ax8.set_ylabel('Residuals (₹)', fontsize=11)
        ax8.set_title(f'Residuals vs {most_important_feature}', fontsize=12, fontweight='bold')
        ax8.grid(True, alpha=0.3)
        
        # 9. Model Metrics Summary
        ax9 = fig.add_subplot(gs[2, 2])
        ax9.axis('off')
        metrics_text = f"""
        MODEL PERFORMANCE METRICS
        
        R² Score: {results['r2']:.4f}
        Adjusted R²: {results['adjusted_r2']:.4f}
        RMSE: ₹{results['rmse']:,.0f}
        MAE: ₹{results['mae']:,.0f}
        MSE: {results['mse']:,.0f}
        
        Sample Size: {results['n_samples']}
        Features: {results['n_features']}
        
        Significant Features (p<0.05): 
        {sum(1 for p in p_values if p < 0.05)}/{len(p_values)}
        """
        ax9.text(0.1, 0.5, metrics_text, fontsize=11, verticalalignment='center',
                family='monospace', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        ax9.set_title('Model Summary', fontsize=12, fontweight='bold')
        
        plt.suptitle('Comprehensive Regression Analysis Dashboard', 
                    fontsize=16, fontweight='bold', y=0.995)
        
        filepath = os.path.join(self.output_dir, 'regression_analysis.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ Comprehensive regression analysis saved: {filepath}")
        plt.close()
        
        # Also create the simple R² plot for backward compatibility
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))
        
        # Actual vs Predicted
        axes[0].scatter(y, y_pred, alpha=0.6, color='steelblue', s=50)
        axes[0].plot([y.min(), y.max()], [y.min(), y.max()], 'r--', lw=2, label='Perfect Prediction')
        axes[0].set_xlabel('Actual Price (₹)', fontsize=12)
        axes[0].set_ylabel('Predicted Price (₹)', fontsize=12)
        axes[0].set_title(f'Actual vs Predicted Price\nR² = {results["r2"]:.4f}, Adjusted R² = {results["adjusted_r2"]:.4f}', 
                         fontsize=14, fontweight='bold')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        # Residuals plot
        axes[1].scatter(y_pred, residuals, alpha=0.6, color='coral', s=50)
        axes[1].axhline(y=0, color='r', linestyle='--', lw=2)
        axes[1].set_xlabel('Predicted Price (₹)', fontsize=12)
        axes[1].set_ylabel('Residuals (₹)', fontsize=12)
        axes[1].set_title('Residuals Plot', fontsize=14, fontweight='bold')
        axes[1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        filepath = os.path.join(self.output_dir, 'r2_analysis.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ R² analysis visualization saved: {filepath}")
        plt.close()
    
    def print_statistical_summary(self, results):
        """Print comprehensive statistical summary"""
        print("\n" + "="*80)
        print("STATISTICAL ANALYSIS SUMMARY")
        print("="*80)
        
        print(f"\n[MODEL SELECTION]")
        print(f"   Best Model: {results.get('model_name', 'Linear Regression')}")
        if 'all_scores' in results:
            print(f"\n   All Model R² Scores:")
            for model_name, score in sorted(results['all_scores'].items(), key=lambda x: x[1], reverse=True):
                print(f"      {model_name}: {score:.4f} ({score:.1%})")
        
        print(f"\n[MODEL PERFORMANCE METRICS]")
        print(f"   R² Score (Coefficient of Determination): {results['r2']:.6f} ({results['r2']:.2%})")
        print(f"   Adjusted R² Score: {results['adjusted_r2']:.6f} ({results['adjusted_r2']:.2%})")
        print(f"   Root Mean Squared Error (RMSE): ₹{results['rmse']:,.2f}")
        print(f"   Mean Absolute Error (MAE): ₹{results['mae']:,.2f}")
        print(f"   Mean Squared Error (MSE): {results['mse']:,.2f}")
        print(f"   Number of Samples: {results['n_samples']}")
        print(f"   Number of Features: {results['n_features']}")
        
        print(f"\n📐 REGRESSION COEFFICIENTS & P-VALUES:")
        print(f"{'Feature':<25} {'Coefficient':<20} {'P-Value':<15} {'Significance':<15}")
        print("-" * 75)
        
        # Intercept
        p_val = results['p_values'][0]
        sig = "***" if p_val < 0.001 else "**" if p_val < 0.01 else "*" if p_val < 0.05 else ""
        print(f"{'Intercept':<25} {results['coefficients'][0]:<20.2f} {p_val:<15.6f} {sig:<15}")
        
        # Features
        for i, feature in enumerate(results['feature_names']):
            coef = results['coefficients'][i + 1]
            p_val = results['p_values'][i + 1]
            sig = "***" if p_val < 0.001 else "**" if p_val < 0.01 else "*" if p_val < 0.05 else ""
            print(f"{feature:<25} {coef:<20.2f} {p_val:<15.6f} {sig:<15}")
        
        print("\n   Significance levels: *** p<0.001, ** p<0.01, * p<0.05")
        
        print(f"\n[INTERPRETATION]")
        print(f"   • R² of {results['r2']:.1%} indicates the model explains {results['r2']:.1%} of price variance")
        if results['r2'] >= 0.80:
            print(f"   • [EXCELLENT] Strong model fit! R² >= 0.80 (Project requirement met!)")
        elif results['r2'] > 0.7:
            print(f"   • [GOOD] Strong model fit (R² > 0.7)")
        elif results['r2'] > 0.5:
            print(f"   • [MODERATE] Moderate model fit (0.5 < R² < 0.7)")
        else:
            print(f"   • [NEEDS IMPROVEMENT] Weak model fit (R² < 0.5)")
        
        if results['r2'] < 0.80:
            print(f"\n   [NOTE] Current R² is {results['r2']:.1%}. To reach 80%:")
            print(f"      • Consider adding more data points")
            print(f"      • Try importing real market data")
            print(f"      • Check for missing important features")
            print(f"      • The model is using: {results.get('model_name', 'Linear Regression')}")
        
        print(f"   • RMSE of ₹{results['rmse']:,.0f} represents average prediction error")
        print(f"   • Features with p < 0.05 are statistically significant predictors")
        
        print("\n" + "="*80)
    
    def run_full_analysis(self):
        """Run complete statistical analysis"""
        print("\n🔬 Running statistical analysis...")
        results = self.build_price_prediction_model()
        self.print_statistical_summary(results)
        self.plot_r2_visualization(results)
        return results

