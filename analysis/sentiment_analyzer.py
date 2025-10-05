import pandas as pd
import nltk
from textblob import TextBlob
import re
import logging

# Download required NLTK data
try:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
except:
    pass

class SentimentAnalyzer:
    """
    Legacy Sentiment Analyzer (TextBlob + Lexicon)
    Untuk backward compatibility
    Gunakan IndoBERTSentimentAnalyzer untuk hasil lebih baik
    """
    
    def __init__(self, language='indonesian', use_indobert=False):
        self.language = language
        self.use_indobert = use_indobert
        self.logger = logging.getLogger('SentimentAnalyzer')
        
        if use_indobert:
            try:
                from analysis.indobert_sentiment_analyzer import IndoBERTSentimentAnalyzer
                self.bert_analyzer = IndoBERTSentimentAnalyzer()
                self.logger.info("Using IndoBERT for sentiment analysis")
            except Exception as e:
                self.logger.warning(f"Failed to load IndoBERT: {str(e)}")
                self.logger.info("Falling back to lexicon-based analysis")
                self.use_indobert = False
                self.bert_analyzer = None
        else:
            self.bert_analyzer = None
        
    def clean_text(self, text):
        """Bersihkan teks dari karakter tidak perlu"""
        if not isinstance(text, str):
            return ""
        
        # Lowercase
        text = text.lower()
        
        # Hapus URL
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        
        # Hapus karakter khusus dan angka
        text = re.sub(r'[^a-zA-Z\s]', ' ', text)
        
        # Hapus extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
        
    def analyze_sentiment_textblob(self, text):
        """Analisis sentimen menggunakan TextBlob (untuk Bahasa Inggris)"""
        try:
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            
            if polarity > 0.1:
                return 'positif'
            elif polarity < -0.1:
                return 'negatif'
            else:
                return 'netral'
        except:
            return 'netral'
    
    def analyze_sentiment_lexicon(self, text):
        """Analisis sentimen berbasis lexicon untuk Bahasa Indonesia"""
        # Kata-kata positif dan negatif (contoh sederhana)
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
    
    def analyze_dataframe(self, df, text_column='text'):
        """Analisis sentimen untuk seluruh dataframe"""
        if self.use_indobert and self.bert_analyzer:
            # Use IndoBERT
            return self.bert_analyzer.analyze_dataframe(df, text_column)
        
        # Use traditional method
        if text_column not in df.columns:
            # Coba kolom alternatif
            for col in ['caption', 'content', 'post']:
                if col in df.columns:
                    text_column = col
                    break
        
        self.logger.info(f"Analyzing sentiment for {len(df)} records (lexicon-based)...")
        
        # Clean text
        df['cleaned_text'] = df[text_column].apply(self.clean_text)
        
        # Analisis sentimen
        if self.language == 'indonesian':
            df['sentiment'] = df['cleaned_text'].apply(self.analyze_sentiment_lexicon)
        else:
            df['sentiment'] = df['cleaned_text'].apply(self.analyze_sentiment_textblob)
        
        # Hitung distribusi sentimen
        sentiment_counts = df['sentiment'].value_counts()
        self.logger.info(f"Sentiment distribution:\n{sentiment_counts}")
        
        return df
    
    def get_sentiment_summary(self, df):
        """Dapatkan ringkasan analisis sentimen"""
        if self.use_indobert and self.bert_analyzer:
            return self.bert_analyzer.get_sentiment_summary(df)
        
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
        
        return summary