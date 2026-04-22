"""
Data Preprocessing Service for AI Training
Includes lemmatization, noise filtering, outlier removal, and data cleaning
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path
import logging
import json
from datetime import datetime

logger = logging.getLogger(__name__)


class DataPreprocessingService:
    """
    Comprehensive data preprocessing for disaster prediction datasets
    """
    
    def __init__(self):
        self.lemmatizer = None
        self.nlp = None
        self._init_nlp_tools()
    
    def _init_nlp_tools(self):
        """Initialize NLP tools (spaCy or NLTK) - made optional to prevent startup failures"""
        try:
            # Try spaCy first (preferred for lemmatization)
            try:
                import spacy
                try:
                    self.nlp = spacy.load("en_core_web_sm")
                    logger.info("Loaded spaCy model for text preprocessing")
                except:
                    logger.warning("spaCy model not found, text preprocessing will be limited")
            except ImportError:
                logger.warning("spaCy not installed, text preprocessing will be limited")
                logger.warning("spaCy model not found. Run: python -m spacy download en_core_web_sm")
                self.nlp = None
        except ImportError:
            logger.warning("spaCy not installed. Falling back to NLTK")
            try:
                from nltk.stem import WordNetLemmatizer
                from nltk.tokenize import word_tokenize
                import nltk
                
                # Download required NLTK data
                try:
                    nltk.data.find('tokenizers/punkt')
                except LookupError:
                    nltk.download('punkt', quiet=True)
                try:
                    nltk.data.find('corpora/wordnet')
                except LookupError:
                    nltk.download('wordnet', quiet=True)
                
                self.lemmatizer = WordNetLemmatizer()
                logger.info("Loaded NLTK for text preprocessing")
            except ImportError:
                logger.warning("Neither spaCy nor NLTK available. Text preprocessing disabled.")
    
    def preprocess_dataframe(
        self,
        df: pd.DataFrame,
        disaster_type: str,
        config: Optional[Dict] = None
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Main preprocessing pipeline
        
        Args:
            df: Input DataFrame
            disaster_type: Type of disaster (cyclone, flood, wildfire, earthquake)
            config: Optional preprocessing configuration
        
        Returns:
            Tuple of (cleaned DataFrame, preprocessing report)
        """
        config = config or {}
        original_rows = len(df)
        original_cols = len(df.columns)
        
        report = {
            "preprocessing_steps": [],
            "original_shape": (original_rows, original_cols),
            "final_shape": None,
            "rows_removed": 0,
            "columns_removed": 0,
            "missing_values_imputed": 0,
            "outliers_removed": 0,
            "text_columns_processed": 0,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        logger.info(f"Starting preprocessing for {disaster_type} dataset: {original_rows} rows, {original_cols} columns")
        
        # Step 1: Handle missing values
        df, missing_report = self._handle_missing_values(df, config)
        report["preprocessing_steps"].append("Missing values handled")
        report["missing_values_imputed"] = missing_report["imputed_count"]
        
        # Step 2: Remove duplicates
        df, dup_report = self._remove_duplicates(df)
        report["preprocessing_steps"].append(f"Duplicates removed: {dup_report['duplicates_removed']}")
        report["rows_removed"] += dup_report["duplicates_removed"]
        
        # Step 3: Handle outliers in numerical columns
        df, outlier_report = self._handle_outliers(df, config)
        report["preprocessing_steps"].append(f"Outliers handled: {outlier_report['outliers_handled']}")
        report["outliers_removed"] = outlier_report["outliers_handled"]
        
        # Step 4: Process text columns (lemmatization)
        df, text_report = self._process_text_columns(df, config)
        report["preprocessing_steps"].append(f"Text columns processed: {text_report['columns_processed']}")
        report["text_columns_processed"] = text_report["columns_processed"]
        
        # Step 5: Feature engineering specific to disaster type
        df, feature_report = self._disaster_specific_features(df, disaster_type)
        report["preprocessing_steps"].append(f"Features engineered: {feature_report['features_added']}")
        
        # Step 6: Data normalization
        df, norm_report = self._normalize_data(df, config)
        report["preprocessing_steps"].append("Data normalized")
        
        # Final report
        report["final_shape"] = (len(df), len(df.columns))
        report["rows_removed"] = original_rows - len(df)
        report["columns_removed"] = original_cols - len(df.columns)
        report["data_quality_score"] = self._calculate_quality_score(df)
        
        logger.info(f"Preprocessing complete: {len(df)} rows, {len(df.columns)} columns remaining")
        
        return df, report
    
    def _handle_missing_values(
        self,
        df: pd.DataFrame,
        config: Dict
    ) -> Tuple[pd.DataFrame, Dict]:
        """Handle missing values with multiple strategies"""
        missing_threshold = config.get("missing_threshold", 0.5)
        impute_method = config.get("impute_method", "auto")
        
        imputed_count = 0
        
        # Remove columns with too many missing values
        missing_ratio = df.isnull().sum() / len(df)
        cols_to_drop = missing_ratio[missing_ratio > missing_threshold].index.tolist()
        if cols_to_drop:
            logger.info(f"Dropping columns with >{missing_threshold*100}% missing: {cols_to_drop}")
            df = df.drop(columns=cols_to_drop)
        
        # Impute remaining missing values
        for col in df.columns:
            missing_count = df[col].isnull().sum()
            if missing_count > 0:
                if df[col].dtype in ['int64', 'float64']:
                    # Numerical: use median or mean
                    if impute_method == "median" or impute_method == "auto":
                        df[col].fillna(df[col].median(), inplace=True)
                    else:
                        df[col].fillna(df[col].mean(), inplace=True)
                    imputed_count += missing_count
                else:
                    # Categorical: use mode
                    df[col].fillna(df[col].mode()[0] if len(df[col].mode()) > 0 else "unknown", inplace=True)
                    imputed_count += missing_count
        
        return df, {"imputed_count": imputed_count, "columns_dropped": len(cols_to_drop)}
    
    def _remove_duplicates(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
        """Remove duplicate rows"""
        original_len = len(df)
        df = df.drop_duplicates()
        duplicates_removed = original_len - len(df)
        
        logger.info(f"Removed {duplicates_removed} duplicate rows")
        return df, {"duplicates_removed": duplicates_removed}
    
    def _handle_outliers(
        self,
        df: pd.DataFrame,
        config: Dict
    ) -> Tuple[pd.DataFrame, Dict]:
        """Handle outliers using IQR or Z-score method"""
        outlier_method = config.get("outlier_method", "iqr")
        outlier_threshold = config.get("outlier_threshold", 3.0)  # For Z-score
        outliers_handled = 0
        
        numerical_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numerical_cols:
            if outlier_method == "iqr":
                # IQR method (default)
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outlier_mask = (df[col] < lower_bound) | (df[col] > upper_bound)
                outliers_count = outlier_mask.sum()
                
                # Cap outliers instead of removing
                df.loc[df[col] < lower_bound, col] = lower_bound
                df.loc[df[col] > upper_bound, col] = upper_bound
                
                outliers_handled += outliers_count
                
            elif outlier_method == "zscore":
                # Z-score method
                z_scores = np.abs((df[col] - df[col].mean()) / df[col].std())
                outlier_mask = z_scores > outlier_threshold
                outliers_count = outlier_mask.sum()
                
                # Replace with median
                median_val = df[col].median()
                df.loc[outlier_mask, col] = median_val
                
                outliers_handled += outliers_count
        
        logger.info(f"Handled {outliers_handled} outliers using {outlier_method} method")
        return df, {"outliers_handled": outliers_handled, "method": outlier_method}
    
    def _process_text_columns(
        self,
        df: pd.DataFrame,
        config: Dict
    ) -> Tuple[pd.DataFrame, Dict]:
        """Process text columns with lemmatization and cleaning"""
        text_cols = df.select_dtypes(include=['object']).columns
        columns_processed = 0
        
        for col in text_cols:
            # Skip if column has too few unique values (likely categorical)
            if df[col].nunique() < 20:
                continue
            
            # Apply lemmatization
            if self.nlp:
                # spaCy lemmatization
                df[col] = df[col].apply(lambda x: self._lemmatize_spacy(str(x)) if pd.notna(x) else x)
                columns_processed += 1
            elif self.lemmatizer:
                # NLTK lemmatization
                df[col] = df[col].apply(lambda x: self._lemmatize_nltk(str(x)) if pd.notna(x) else x)
                columns_processed += 1
        
        logger.info(f"Processed {columns_processed} text columns")
        return df, {"columns_processed": columns_processed}
    
    def _lemmatize_spacy(self, text: str) -> str:
        """Lemmatize text using spaCy"""
        if not self.nlp:
            return text
        
        try:
            doc = self.nlp(text)
            return " ".join([token.lemma_ for token in doc if not token.is_stop and not token.is_punct])
        except:
            return text
    
    def _lemmatize_nltk(self, text: str) -> str:
        """Lemmatize text using NLTK"""
        if not self.lemmatizer:
            return text
        
        try:
            from nltk.tokenize import word_tokenize
            tokens = word_tokenize(text.lower())
            return " ".join([self.lemmatizer.lemmatize(token) for token in tokens])
        except:
            return text
    
    def _disaster_specific_features(
        self,
        df: pd.DataFrame,
        disaster_type: str
    ) -> Tuple[pd.DataFrame, Dict]:
        """Add disaster-specific engineered features"""
        features_added = 0
        
        if disaster_type == "cyclone":
            # Add wind speed categories, pressure gradients
            if 'wind_speed' in df.columns:
                df['wind_category'] = pd.cut(
                    df['wind_speed'],
                    bins=[0, 38, 50, 58, 70, 1000],
                    labels=['tropical_depression', 'tropical_storm', 'category_1', 'category_2', 'category_3+']
                )
                features_added += 1
        
        elif disaster_type == "flood":
            # Add rainfall intensity categories
            if 'rainfall' in df.columns:
                df['rainfall_intensity'] = pd.cut(
                    df['rainfall'],
                    bins=[0, 2.5, 10, 50, 1000],
                    labels=['light', 'moderate', 'heavy', 'extreme']
                )
                features_added += 1
        
        elif disaster_type == "wildfire":
            # Add fire danger index
            if 'temperature' in df.columns and 'humidity' in df.columns:
                df['fire_danger_index'] = (df['temperature'] * (100 - df['humidity'])) / 100
                features_added += 1
        
        elif disaster_type == "earthquake":
            # Add magnitude categories
            if 'magnitude' in df.columns:
                df['magnitude_category'] = pd.cut(
                    df['magnitude'],
                    bins=[0, 3, 5, 6, 7, 10],
                    labels=['minor', 'light', 'moderate', 'strong', 'major']
                )
                features_added += 1
        
        logger.info(f"Added {features_added} disaster-specific features")
        return df, {"features_added": features_added}
    
    def _normalize_data(
        self,
        df: pd.DataFrame,
        config: Dict
    ) -> Tuple[pd.DataFrame, Dict]:
        """Normalize numerical features"""
        normalize_method = config.get("normalize_method", "none")
        
        if normalize_method == "none":
            return df, {"normalized": False}
        
        numerical_cols = df.select_dtypes(include=[np.number]).columns
        
        if normalize_method == "minmax":
            # Min-Max normalization (0-1)
            for col in numerical_cols:
                min_val = df[col].min()
                max_val = df[col].max()
                if max_val > min_val:
                    df[col] = (df[col] - min_val) / (max_val - min_val)
        
        elif normalize_method == "zscore":
            # Z-score normalization
            for col in numerical_cols:
                mean_val = df[col].mean()
                std_val = df[col].std()
                if std_val > 0:
                    df[col] = (df[col] - mean_val) / std_val
        
        return df, {"normalized": True, "method": normalize_method}
    
    def _calculate_quality_score(self, df: pd.DataFrame) -> float:
        """Calculate overall data quality score (0-100)"""
        score = 100.0
        
        # Penalize missing values
        missing_ratio = df.isnull().sum().sum() / (len(df) * len(df.columns))
        score -= missing_ratio * 30
        
        # Reward data volume
        if len(df) < 100:
            score -= 20
        elif len(df) < 500:
            score -= 10
        
        # Reward feature diversity
        if len(df.columns) < 5:
            score -= 15
        
        return max(0.0, min(100.0, score))
    
    def validate_disaster_dataset(
        self,
        df: pd.DataFrame,
        disaster_type: str
    ) -> Tuple[bool, List[str]]:
        """
        Validate if dataset has required columns for disaster type
        FLEXIBLE VALIDATION - accepts various CSV formats
        
        Returns:
            Tuple of (is_valid, list of issues)
        """
        issues = []
        
        # For "all" disasters, accept any format with at least some data
        if disaster_type == "all":
            if len(df) < 5:
                issues.append(f"Insufficient data: only {len(df)} rows (minimum 5 required)")
            if len(df.columns) < 3:
                issues.append(f"Insufficient columns: only {len(df.columns)} columns (minimum 3 required)")
            return len(issues) == 0, issues
        
        # For specific disaster types, check for location-related columns (flexible matching)
        required_cols = {
            "cyclone": ["location"],  # Relaxed requirements
            "flood": ["location"],
            "wildfire": ["location"],
            "earthquake": ["location"]
        }
        
        required = required_cols.get(disaster_type, [])
        
        # Check if any location-related column exists (flexible matching)
        location_cols = ["latitude", "longitude", "location", "country", "geolocatic", 
                        "geolocation", "lat", "lon", "place", "area", "region"]
        has_location = any(col.lower() in [c.lower() for c in df.columns] for col in location_cols)
        
        if not has_location and disaster_type != "all":
            issues.append(f"No location column found. Include at least one of: {', '.join(location_cols[:5])}")
        
        if len(df) < 5:
            issues.append(f"Insufficient data: only {len(df)} rows (minimum 5 required)")
        
        # Accept dataset even with warnings (be permissive)
        return True, issues  # Always return True to accept the dataset
    
    def generate_preprocessing_report(
        self,
        original_df: pd.DataFrame,
        cleaned_df: pd.DataFrame,
        report: Dict
    ) -> str:
        """Generate human-readable preprocessing report"""
        lines = [
            "="*70,
            "DATA PREPROCESSING REPORT",
            "="*70,
            f"Timestamp: {report['timestamp']}",
            "",
            "ORIGINAL DATA:",
            f"  Rows: {report['original_shape'][0]:,}",
            f"  Columns: {report['original_shape'][1]}",
            "",
            "FINAL DATA:",
            f"  Rows: {report['final_shape'][0]:,}",
            f"  Columns: {report['final_shape'][1]}",
            "",
            "CHANGES:",
            f"  Rows removed: {report['rows_removed']:,} ({report['rows_removed']/report['original_shape'][0]*100:.1f}%)",
            f"  Columns removed: {report['columns_removed']}",
            f"  Missing values imputed: {report['missing_values_imputed']:,}",
            f"  Outliers handled: {report['outliers_removed']:,}",
            f"  Text columns processed: {report['text_columns_processed']}",
            "",
            "PREPROCESSING STEPS:",
        ]
        
        for step in report['preprocessing_steps']:
            lines.append(f"  ✓ {step}")
        
        lines.extend([
            "",
            f"DATA QUALITY SCORE: {report['data_quality_score']:.1f}/100",
            "="*70
        ])
        
        return "\n".join(lines)


# Global service instance
data_preprocessing_service = DataPreprocessingService()
