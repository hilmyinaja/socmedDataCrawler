import pandas as pd
from collections import Counter
import re
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory
import logging

class WordFrequencyAnalyzer:
    def __init__(self):
        self.logger = logging.getLogger('WordFrequencyAnalyzer')
        factory = StopWordRemoverFactory()
        self.stopword_remover = factory.create_stop_word_remover()
        
        # Stopwords tambahan
        self.custom_stopwords = [
            'yang', 'di', 'ke', 'dari', 'untuk', 'pada', 'dengan', 'adalah',
            'ini', 'itu', 'dan', 'atau', 'tidak', 'ada', 'juga', 'akan',
            'telah', 'sudah', 'masih', 'bisa', 'dapat', 'harus', 'sangat',
            'ya', 'iya', 'kalo', 'kalau', 'aja', 'saja', 'dong', 'sih',
            'deh', 'kok', 'loh', 'yg', 'dgn', 'utk', 'krn', 'jd', 'pd',
            'the', 'a', 'an', 'is', 'are', 'was', 'were', 'in', 'on', 'at'
        ]
        
    def clean_and_tokenize(self, text):
        """Bersihkan dan tokenize teks"""
        if not isinstance(text, str):
            return []
        
        # Lowercase
        text = text.lower()
        
        # Hapus URL
        text = re.sub(r'http\S+|www\S+|https\S+', '', text)
        
        # Hapus mention dan hashtag symbols (tapi pertahankan kata-katanya)
        text = re.sub(r'[@#]', '', text)
        
        # Ekstrak kata-kata (minimal 3 karakter)
        words = re.findall(r'\b[a-z]{3,}\b', text)
        
        # Filter stopwords
        words = [w for w in words if w not in self.custom_stopwords]
        
        return words
        
    def get_word_frequency(self, df, text_column='text', top_n=50):
        """Dapatkan frekuensi kata dari dataframe"""
        if text_column not in df.columns:
            # Coba kolom alternatif
            for col in ['caption', 'content', 'cleaned_text']:
                if col in df.columns:
                    text_column = col
                    break
        
        self.logger.info(f"Analyzing word frequency from {len(df)} records...")
        
        all_words = []
        for text in df[text_column]:
            words = self.clean_and_tokenize(text)
            all_words.extend(words)
        
        # Hitung frekuensi
        word_freq = Counter(all_words)
        
        # Ambil top N kata
        top_words = word_freq.most_common(top_n)
        
        self.logger.info(f"Found {len(word_freq)} unique words")
        self.logger.info(f"Top 10 words: {top_words[:10]}")
        
        # Return both list of tuples and dict
        # List for display, dict for wordcloud
        word_freq_dict = dict(word_freq)
        
        return top_words, word_freq_dict
        
    def create_frequency_dataframe(self, word_freq_list):
        """Buat dataframe dari hasil frekuensi kata"""
        df_freq = pd.DataFrame(word_freq_list, columns=['word', 'frequency'])
        return df_freq
        
    def generate_wordcloud(self, word_freq, output_path='wordcloud.png', width=1200, height=600):
        """Generate word cloud visualization"""
        try:
            # Convert word_freq to proper format if needed
            if isinstance(word_freq, list):
                # If it's a list of tuples [(word, freq), ...]
                word_freq = dict(word_freq)
            elif isinstance(word_freq, dict):
                # Ensure all frequencies are numeric
                word_freq = {str(word): int(freq) if isinstance(freq, (int, float, str)) and str(freq).isdigit() else 1 
                            for word, freq in word_freq.items() if word and freq}
            else:
                # If it's a Counter object, convert to dict
                word_freq = dict(word_freq)
            
            # Filter out any invalid entries
            word_freq_clean = {}
            for word, freq in word_freq.items():
                try:
                    # Ensure word is string and freq is numeric
                    word_str = str(word).strip()
                    
                    # Convert frequency to integer
                    if isinstance(freq, str):
                        freq_int = int(freq) if freq.isdigit() else 1
                    else:
                        freq_int = int(freq)
                    
                    # Only add if valid
                    if word_str and freq_int > 0:
                        word_freq_clean[word_str] = freq_int
                        
                except (ValueError, TypeError):
                    continue
            
            if not word_freq_clean:
                self.logger.error("No valid word frequencies after cleaning")
                return None
            
            self.logger.info(f"Generating wordcloud with {len(word_freq_clean)} words")
            
            wordcloud = WordCloud(
                width=width,
                height=height,
                background_color='white',
                colormap='viridis',
                max_words=100,
                relative_scaling=0.5,
                min_font_size=10
            ).generate_from_frequencies(word_freq_clean)
            
            plt.figure(figsize=(15, 8))
            plt.imshow(wordcloud, interpolation='bilinear')
            plt.axis('off')
            plt.title('Word Cloud - Kata yang Sering Muncul', fontsize=16, pad=20)
            plt.tight_layout(pad=0)
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            self.logger.info(f"Word cloud saved to {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Error generating word cloud: {str(e)}")
            import traceback
            traceback.print_exc()
            return None
            
    def plot_top_words(self, top_words, output_path='top_words.png', top_n=20):
        """Plot bar chart untuk kata-kata teratas"""
        try:
            words, frequencies = zip(*top_words[:top_n])
            
            plt.figure(figsize=(12, 8))
            plt.barh(range(len(words)), frequencies, color='steelblue')
            plt.yticks(range(len(words)), words)
            plt.xlabel('Frekuensi', fontsize=12)
            plt.ylabel('Kata', fontsize=12)
            plt.title(f'Top {top_n} Kata yang Paling Sering Muncul', fontsize=14, pad=20)
            plt.gca().invert_yaxis()
            
            # Tambahkan nilai di ujung bar
            for i, freq in enumerate(frequencies):
                plt.text(freq, i, f' {freq}', va='center')
            
            plt.tight_layout()
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            self.logger.info(f"Top words chart saved to {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Error plotting top words: {str(e)}")
            return None
            
    def analyze_words_by_sentiment(self, df, text_column='text', sentiment_column='sentiment'):
        """Analisis kata-kata berdasarkan sentimen"""
        if sentiment_column not in df.columns:
            self.logger.warning("Sentiment column not found. Run sentiment analysis first.")
            return None
        
        results = {}
        
        for sentiment in df[sentiment_column].unique():
            df_sentiment = df[df[sentiment_column] == sentiment]
            
            all_words = []
            for text in df_sentiment[text_column]:
                words = self.clean_and_tokenize(text)
                all_words.extend(words)
            
            word_freq = Counter(all_words)
            top_words = word_freq.most_common(20)
            
            results[sentiment] = {
                'top_words': top_words,
                'total_words': len(all_words),
                'unique_words': len(word_freq)
            }
        
        return results