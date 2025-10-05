import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import logging

class TrendAnalyzer:
    def __init__(self):
        self.logger = logging.getLogger('TrendAnalyzer')
        
    def parse_timestamp(self, df, timestamp_column='timestamp'):
        """Parse timestamp ke format datetime"""
        try:
            df[timestamp_column] = pd.to_datetime(df[timestamp_column], errors='coerce')
            
            # Drop rows dengan timestamp invalid
            df = df.dropna(subset=[timestamp_column])
            
            # Extract komponen tanggal
            df['date'] = df[timestamp_column].dt.date
            df['hour'] = df[timestamp_column].dt.hour
            df['day_of_week'] = df[timestamp_column].dt.day_name()
            df['month'] = df[timestamp_column].dt.month
            df['year'] = df[timestamp_column].dt.year
            
            self.logger.info(f"Parsed {len(df)} records with valid timestamps")
            return df
            
        except Exception as e:
            self.logger.error(f"Error parsing timestamp: {str(e)}")
            return df
            
    def get_daily_frequency(self, df):
        """Dapatkan frekuensi posting per hari"""
        if 'date' not in df.columns:
            df = self.parse_timestamp(df)
        
        daily_freq = df.groupby('date').size().reset_index(name='count')
        daily_freq = daily_freq.sort_values('date')
        
        return daily_freq
        
    def get_peak_date(self, df):
        """Temukan tanggal dengan aktivitas tertinggi (peak trend)"""
        daily_freq = self.get_daily_frequency(df)
        
        if daily_freq.empty:
            return None
        
        peak_row = daily_freq.loc[daily_freq['count'].idxmax()]
        
        peak_info = {
            'peak_date': peak_row['date'],
            'post_count': peak_row['count'],
            'average_daily': daily_freq['count'].mean(),
            'total_days': len(daily_freq)
        }
        
        self.logger.info(f"Peak trend date: {peak_info['peak_date']} with {peak_info['post_count']} posts")
        
        return peak_info
        
    def get_top_peak_dates(self, df, top_n=5):
        """Dapatkan N tanggal dengan aktivitas tertinggi"""
        daily_freq = self.get_daily_frequency(df)
        
        if daily_freq.empty:
            return None
        
        top_dates = daily_freq.nlargest(top_n, 'count')
        
        return top_dates
        
    def get_hourly_pattern(self, df):
        """Analisis pola posting per jam"""
        if 'hour' not in df.columns:
            df = self.parse_timestamp(df)
        
        hourly_freq = df.groupby('hour').size().reset_index(name='count')
        hourly_freq = hourly_freq.sort_values('hour')
        
        return hourly_freq
        
    def get_weekly_pattern(self, df):
        """Analisis pola posting per hari dalam seminggu"""
        if 'day_of_week' not in df.columns:
            df = self.parse_timestamp(df)
        
        # Urutan hari
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        weekly_freq = df.groupby('day_of_week').size().reset_index(name='count')
        weekly_freq['day_of_week'] = pd.Categorical(weekly_freq['day_of_week'], categories=day_order, ordered=True)
        weekly_freq = weekly_freq.sort_values('day_of_week')
        
        return weekly_freq
        
    def plot_daily_trend(self, df, output_path='daily_trend.png'):
        """Plot trend harian"""
        try:
            daily_freq = self.get_daily_frequency(df)
            
            if daily_freq.empty:
                self.logger.warning("No data to plot")
                return None
            
            plt.figure(figsize=(14, 6))
            plt.plot(daily_freq['date'], daily_freq['count'], marker='o', linewidth=2, markersize=4)
            plt.xlabel('Tanggal', fontsize=12)
            plt.ylabel('Jumlah Post', fontsize=12)
            plt.title('Trend Posting Harian', fontsize=14, pad=20)
            plt.xticks(rotation=45, ha='right')
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            self.logger.info(f"Daily trend chart saved to {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Error plotting daily trend: {str(e)}")
            return None
            
    def plot_hourly_pattern(self, df, output_path='hourly_pattern.png'):
        """Plot pola jam posting"""
        try:
            hourly_freq = self.get_hourly_pattern(df)
            
            plt.figure(figsize=(12, 6))
            plt.bar(hourly_freq['hour'], hourly_freq['count'], color='coral')
            plt.xlabel('Jam (0-23)', fontsize=12)
            plt.ylabel('Jumlah Post', fontsize=12)
            plt.title('Pola Posting Per Jam', fontsize=14, pad=20)
            plt.xticks(range(0, 24))
            plt.grid(True, alpha=0.3, axis='y')
            plt.tight_layout()
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            self.logger.info(f"Hourly pattern chart saved to {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Error plotting hourly pattern: {str(e)}")
            return None
            
    def plot_weekly_pattern(self, df, output_path='weekly_pattern.png'):
        """Plot pola hari dalam seminggu"""
        try:
            weekly_freq = self.get_weekly_pattern(df)
            
            plt.figure(figsize=(10, 6))
            plt.bar(range(len(weekly_freq)), weekly_freq['count'], color='teal')
            plt.xlabel('Hari', fontsize=12)
            plt.ylabel('Jumlah Post', fontsize=12)
            plt.title('Pola Posting Per Hari dalam Seminggu', fontsize=14, pad=20)
            plt.xticks(range(len(weekly_freq)), ['Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab', 'Min'])
            plt.grid(True, alpha=0.3, axis='y')
            plt.tight_layout()
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            self.logger.info(f"Weekly pattern chart saved to {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Error plotting weekly pattern: {str(e)}")
            return None
            
    def plot_sentiment_over_time(self, df, output_path='sentiment_trend.png'):
        """Plot trend sentimen dari waktu ke waktu"""
        try:
            if 'sentiment' not in df.columns or 'date' not in df.columns:
                self.logger.warning("Sentiment or date column not found")
                return None
            
            sentiment_daily = df.groupby(['date', 'sentiment']).size().reset_index(name='count')
            sentiment_pivot = sentiment_daily.pivot(index='date', columns='sentiment', values='count').fillna(0)
            
            plt.figure(figsize=(14, 6))
            
            colors = {'positif': 'green', 'negatif': 'red', 'netral': 'gray'}
            for sentiment in sentiment_pivot.columns:
                color = colors.get(sentiment, 'blue')
                plt.plot(sentiment_pivot.index, sentiment_pivot[sentiment], 
                        marker='o', label=sentiment.capitalize(), linewidth=2, color=color)
            
            plt.xlabel('Tanggal', fontsize=12)
            plt.ylabel('Jumlah Post', fontsize=12)
            plt.title('Trend Sentimen dari Waktu ke Waktu', fontsize=14, pad=20)
            plt.legend()
            plt.xticks(rotation=45, ha='right')
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            self.logger.info(f"Sentiment trend chart saved to {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Error plotting sentiment trend: {str(e)}")
            return None