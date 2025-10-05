import pandas as pd
import numpy as np
import re
import logging
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
from torch.nn.functional import softmax

class IndoBERTSentimentAnalyzer:
    """
    Sentiment Analyzer menggunakan IndoBERT
    Model: indobenchmark/indobert-base-p1 atau fine-tuned variant
    """
    
    def __init__(self, model_name='mdhugol/indonesia-bert-sentiment-classification'):
        """
        Initialize IndoBERT model
        
        Args:
            model_name: HuggingFace model name
                - 'mdhugol/indonesia-bert-sentiment-classification' (recommended)
                - 'indobenchmark/indobert-base-p1' (base model)
                - 'w11wo/indonesian-roberta-base-sentiment-classifier'
        """
        self.logger = logging.getLogger('IndoBERTSentiment')
        self.model_name = model_name
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        self.logger.info(f"Loading IndoBERT model: {model_name}")
        self.logger.info(f"Using device: {self.device}")
        
        try:
            # Load tokenizer dan model
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
            self.model.to(self.device)
            self.model.eval()
            
            # Label mapping (tergantung model)
            self.label_mapping = {
                0: 'negatif',
                1: 'netral', 
                2: 'positif'
            }
            
            self.logger.info("✓ IndoBERT model loaded successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to load model: {str(e)}")
            self.logger.warning("Falling back to rule-based method")
            self.model = None
            self.tokenizer = None
    
    def clean_text(self, text):
        """Bersihkan teks dari karakter tidak perlu"""
        if not isinstance(text, str):
            return ""
        
        # Lowercase
        text = text.lower()
        
        # Hapus URL
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        
        # Hapus mention dan hashtag symbols (tapi pertahankan kata-katanya)
        text = re.sub(r'[@#]', '', text)
        
        # Hapus emoji dan special characters (opsional)
        # text = re.sub(r'[^\w\s]', ' ', text)
        
        # Hapus extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def predict_sentiment_bert(self, text, return_confidence=False):
        """
        Prediksi sentimen menggunakan IndoBERT
        
        Args:
            text: Input text
            return_confidence: Return confidence scores if True
            
        Returns:
            sentiment label or (label, confidence_scores)
        """
        if not self.model or not self.tokenizer:
            return self.predict_sentiment_lexicon(text)
        
        try:
            # Clean text
            text = self.clean_text(text)
            
            if not text or len(text) < 3:
                return ('netral', {}) if return_confidence else 'netral'
            
            # Tokenize
            inputs = self.tokenizer(
                text,
                return_tensors='pt',
                truncation=True,
                max_length=512,
                padding=True
            ).to(self.device)
            
            # Predict
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
                probs = softmax(logits, dim=1)
            
            # Get prediction
            predicted_class = torch.argmax(probs, dim=1).item()
            confidence_scores = {
                'negatif': probs[0][0].item(),
                'netral': probs[0][1].item() if probs.shape[1] > 1 else 0.0,
                'positif': probs[0][2].item() if probs.shape[1] > 2 else 0.0
            }
            
            sentiment = self.label_mapping.get(predicted_class, 'netral')
            
            if return_confidence:
                return sentiment, confidence_scores
            return sentiment
            
        except Exception as e:
            self.logger.warning(f"BERT prediction failed: {str(e)}, using fallback")
            return self.predict_sentiment_lexicon(text)
    
    def predict_sentiment_lexicon(self, text):
        """Fallback: Lexicon-based sentiment (jika BERT gagal)"""
        positive_words = [
            'kualitas bagus', 'terbaik', 'lebih baik', 'berkualitas', 'menjaga kualitas',
            'standar internasional', 'jujur', 'aman', 'terpercaya', 'irit', 'hemat', 'awet',
            'tarikan enteng', 'mesin halus', 'ramah', 'nyaman', 'bersih', 'terbaik', 'profesional',
            'bisa qris', 'cashless', 'ga antri', 'fasilitas juara', 'kemandirian energi',
            'mengurangi impor', 'sejalan dengan kebijakan', 'aman', 'sesuai aturan', 'lazim dilakukan',
            'diperbolehkan', 'cinta pertamina', 'kebanggaan', 'nasionalisme', 'percaya'
        ]
        
        negative_words = [
            'oplosan', 'menipu', 'curang', 'ditipu', 'ngibul', 'bohongin', 'busuk', 'sampah',
            'ampas', 'jelek', 'bobrok', 'buruk', 'kualitas rendah', 'tidak berkualitas',
            'tidak layak jual', 'kotor', 'tercemar', 'merusak mesin', 'tidak percaya', 'trust issue',
            'ragu', 'langka', 'kosong', 'habis', 'susah', 'sulit', 'antri panjang', 'membludak',
            'antrean', 'boros', 'ngempos', 'brebet', 'mogok', 'rusak', 'masalah', 'krisis', 'korupsi',
            'rugi', 'monopoli', 'terpaksa', 'dipaksa', 'menghambat', 'mempersulit', 'nyusahin', 'PHK',
            'pengangguran', 'kecewa', 'kesel', 'resah', 'jengkel', 'muak', 'emosi', 'marah', 'kasihan',
            'sedih', 'sakit', 'nyesek', 'tolol', 'goblok', 'dungu', 'bego', 'bodoh', 'bajingan', 'bangsat',
            'anjing', 'asu', 'jancok', 'kontol', 'bahlul'
        ]
        
        text = text.lower()
        words = text.split()
        
        pos_count = sum(1 for word in words if word in positive_words)
        neg_count = sum(1 for word in words if word in negative_words)
        
        if pos_count > neg_count:
            return 'positif'
        elif neg_count > pos_count:
            return 'negatif'
        else:
            return 'netral'
    
    def analyze_dataframe(self, df, text_column='text', batch_size=32):
        """
        Analisis sentimen untuk seluruh dataframe dengan batching
        
        Args:
            df: pandas DataFrame
            text_column: nama kolom yang berisi text
            batch_size: ukuran batch untuk processing
        """
        # Cari kolom text
        if text_column not in df.columns:
            for col in ['caption', 'content', 'post', 'text']:
                if col in df.columns:
                    text_column = col
                    break
        
        self.logger.info(f"Analyzing sentiment for {len(df)} records using IndoBERT...")
        
        # Clean text
        df['cleaned_text'] = df[text_column].apply(self.clean_text)
        
        # Analyze sentiment
        sentiments = []
        confidence_scores = []
        
        total = len(df)
        
        for idx, text in enumerate(df['cleaned_text']):
            if idx % 10 == 0:
                self.logger.info(f"Processing {idx}/{total} ({idx/total*100:.1f}%)")
            
            sentiment, scores = self.predict_sentiment_bert(text, return_confidence=True)
            sentiments.append(sentiment)
            confidence_scores.append(scores)
        
        df['sentiment'] = sentiments
        df['sentiment_confidence'] = confidence_scores
        
        # Extract confidence for each label
        df['confidence_positif'] = df['sentiment_confidence'].apply(lambda x: x.get('positif', 0))
        df['confidence_negatif'] = df['sentiment_confidence'].apply(lambda x: x.get('negatif', 0))
        df['confidence_netral'] = df['sentiment_confidence'].apply(lambda x: x.get('netral', 0))
        
        # Hitung distribusi
        sentiment_counts = df['sentiment'].value_counts()
        self.logger.info(f"\nSentiment distribution:\n{sentiment_counts}")
        
        return df
    
    def get_sentiment_summary(self, df):
        """Dapatkan ringkasan analisis sentimen"""
        if 'sentiment' not in df.columns:
            return None
        
        total = len(df)
        sentiment_counts = df['sentiment'].value_counts()
        
        summary = {
            'total_data': total,
            'positif': sentiment_counts.get('positif', 0),
            'negatif': sentiment_counts.get('negatif', 0),
            'netral': sentiment_counts.get('netral', 0),
            'positif_percentage': (sentiment_counts.get('positif', 0) / total * 100) if total > 0 else 0,
            'negatif_percentage': (sentiment_counts.get('negatif', 0) / total * 100) if total > 0 else 0,
            'netral_percentage': (sentiment_counts.get('netral', 0) / total * 100) if total > 0 else 0
        }
        
        # Tambah average confidence
        if 'confidence_positif' in df.columns:
            summary['avg_confidence_positif'] = df['confidence_positif'].mean()
            summary['avg_confidence_negatif'] = df['confidence_negatif'].mean()
            summary['avg_confidence_netral'] = df['confidence_netral'].mean()
        
        return summary
    
    def analyze_single_text(self, text, verbose=False):
        """
        Analisis sentimen untuk single text dengan detail
        
        Args:
            text: Input text
            verbose: Show detailed output
            
        Returns:
            dict with sentiment and confidence scores
        """
        sentiment, scores = self.predict_sentiment_bert(text, return_confidence=True)
        
        result = {
            'text': text,
            'sentiment': sentiment,
            'confidence_scores': scores,
            'cleaned_text': self.clean_text(text)
        }
        
        if verbose:
            print(f"\nText: {text}")
            print(f"Cleaned: {result['cleaned_text']}")
            print(f"Sentiment: {sentiment}")
            print(f"Confidence Scores:")
            for label, score in scores.items():
                print(f"  {label}: {score:.4f} ({score*100:.2f}%)")
        
        return result