import os
import sys
import pandas as pd
from datetime import datetime
import logging

# Import crawlers
from crawlers.twitter_crawler import TwitterCrawler
from crawlers.facebook_crawler import FacebookCrawler
from crawlers.instagram_crawler import InstagramCrawler
from crawlers.tiktok_crawler import TikTokCrawler

# Import analyzers
from analysis.sentiment_analyzer import SentimentAnalyzer
from analysis.word_frequency import WordFrequencyAnalyzer
from analysis.trend_analyzer import TrendAnalyzer

# Import settings
from config.settings import DATA_RAW_PATH, DATA_PROCESSED_PATH, LOGS_PATH

def setup_directories():
    """Buat direktori yang diperlukan"""
    directories = [DATA_RAW_PATH, DATA_PROCESSED_PATH, LOGS_PATH]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    print("✓ Directories created successfully")

def crawl_social_media(platform, keyword, max_posts=50):
    """Crawl data dari platform media sosial"""
    print(f"\n{'='*60}")
    print(f"Starting crawl: {platform}")
    print(f"Keyword: {keyword}")
    print(f"Max posts: {max_posts}")
    print(f"{'='*60}\n")
    
    crawler = None
    
    try:
        if platform.lower() == 'twitter':
            crawler = TwitterCrawler()
            crawler.setup_driver()
            if crawler.login():
                data = crawler.crawl_tweets(keyword, max_posts)
                filename = crawler.save_to_csv()
                return filename
            else:
                print("❌ Login failed. Check your credentials in config/settings.py")
                return None
                
        elif platform.lower() == 'facebook':
            crawler = FacebookCrawler()
            crawler.setup_driver()
            if crawler.login():
                data = crawler.crawl_posts(keyword, max_posts)
                filename = crawler.save_to_csv()
                return filename
            else:
                print("❌ Login failed. Check your credentials in config/settings.py")
                return None
                
        elif platform.lower() == 'instagram':
            crawler = InstagramCrawler()
            crawler.setup_driver()
            if crawler.login():
                data = crawler.crawl_posts(keyword, max_posts)
                filename = crawler.save_to_csv()
                return filename
            else:
                print("❌ Login failed. Check your credentials in config/settings.py")
                return None
                
        elif platform.lower() == 'tiktok':
            crawler = TikTokCrawler()
            crawler.setup_driver()
            data = crawler.crawl_videos(keyword, max_posts)
            
            # Check if any data was collected
            if crawler.data and len(crawler.data) > 0:
                filename = crawler.save_to_csv()
                return filename
            else:
                print("⚠️  No data was collected")
                print("💡 TikTok might require login or have changed structure")
                return None
        else:
            print(f"❌ Unknown platform: {platform}")
            return None
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Crawling interrupted by user (Ctrl+C)")
        # Save data yang sudah terkumpul
        if crawler and crawler.data:
            print(f"Saving {len(crawler.data)} collected items...")
            filename = crawler.save_to_csv()
            print(f"✓ Partial data saved to: {filename}")
            return filename
        return None
        
    except ConnectionResetError as e:
        print(f"\n❌ Connection lost: {str(e)}")
        print("💡 Tips: Check your internet connection and try again")
        if crawler and crawler.data:
            print(f"Saving {len(crawler.data)} collected items...")
            filename = crawler.save_to_csv()
            return filename
        return None
        
    except Exception as e:
        print(f"❌ Error during crawling: {str(e)}")
        import traceback
        traceback.print_exc()
        if crawler and crawler.data:
            print(f"\nSaving {len(crawler.data)} collected items before exit...")
            filename = crawler.save_to_csv()
            return filename
        return None
        
    finally:
        # Always close browser
        if crawler:
            try:
                crawler.close()
            except:
                pass

def analyze_data(csv_file, language='indonesian', use_indobert=True):
    """Analisis data yang sudah di-crawl"""
    print(f"\n{'='*60}")
    print(f"Starting Analysis")
    print(f"File: {csv_file}")
    print(f"Method: {'IndoBERT (AI)' if use_indobert else 'Lexicon-based'}")
    print(f"{'='*60}\n")
    
    try:
        # Load data
        df = pd.read_csv(csv_file)
        print(f"✓ Loaded {len(df)} records")
        
        # 1. Sentiment Analysis
        print("\n📊 Running Sentiment Analysis...")
        
        if use_indobert:
            try:
                from analysis.indobert_sentiment_analyzer import IndoBERTSentimentAnalyzer
                sentiment_analyzer = IndoBERTSentimentAnalyzer()
                df = sentiment_analyzer.analyze_dataframe(df)
                print("  Using IndoBERT (Deep Learning)")
            except Exception as e:
                print(f"  ⚠️  IndoBERT failed: {str(e)}")
                print("  Falling back to lexicon-based method...")
                from analysis.sentiment_analyzer import SentimentAnalyzer
                sentiment_analyzer = SentimentAnalyzer(language=language)
                df = sentiment_analyzer.analyze_dataframe(df)
        else:
            from analysis.sentiment_analyzer import SentimentAnalyzer
            sentiment_analyzer = SentimentAnalyzer(language=language)
            df = sentiment_analyzer.analyze_dataframe(df)
        
        sentiment_summary = sentiment_analyzer.get_sentiment_summary(df)
        print(f"\n  Sentiment Summary:")
        print(f"  - Positif: {sentiment_summary['positif']} ({sentiment_summary['positif_percentage']:.1f}%)")
        print(f"  - Negatif: {sentiment_summary['negatif']} ({sentiment_summary['negatif_percentage']:.1f}%)")
        print(f"  - Netral: {sentiment_summary['netral']} ({sentiment_summary['netral_percentage']:.1f}%)")
        
        # Show confidence if using IndoBERT
        if use_indobert and 'avg_confidence_positif' in sentiment_summary:
            print(f"\n  Average Confidence Scores:")
            print(f"  - Positif: {sentiment_summary['avg_confidence_positif']:.3f}")
            print(f"  - Negatif: {sentiment_summary['avg_confidence_negatif']:.3f}")
            print(f"  - Netral: {sentiment_summary['avg_confidence_netral']:.3f}")
        
        # 2. Word Frequency Analysis
        print("\n📝 Running Word Frequency Analysis...")
        word_analyzer = WordFrequencyAnalyzer()
        top_words, word_freq = word_analyzer.get_word_frequency(df, top_n=50)
        
        print(f"\n  Top 10 Most Frequent Words:")
        for i, (word, freq) in enumerate(top_words[:10], 1):
            print(f"  {i}. {word}: {freq}")
        
        # Save word frequency
        df_word_freq = word_analyzer.create_frequency_dataframe(top_words)
        word_freq_file = csv_file.replace('.csv', '_word_frequency.csv')
        df_word_freq.to_csv(word_freq_file, index=False)
        print(f"  ✓ Word frequency saved to {word_freq_file}")
        
        # Generate visualizations
        wordcloud_file = csv_file.replace('.csv', '_wordcloud.png')
        word_analyzer.generate_wordcloud(word_freq, wordcloud_file)
        
        top_words_chart = csv_file.replace('.csv', '_top_words.png')
        word_analyzer.plot_top_words(top_words, top_words_chart)
        
        # 3. Trend Analysis
        print("\n📈 Running Trend Analysis...")
        trend_analyzer = TrendAnalyzer()
        df = trend_analyzer.parse_timestamp(df)
        
        # Peak date
        peak_info = trend_analyzer.get_peak_date(df)
        if peak_info:
            print(f"\n  Peak Trend Information:")
            print(f"  - Peak Date: {peak_info['peak_date']}")
            print(f"  - Post Count on Peak: {peak_info['post_count']}")
            print(f"  - Average Daily Posts: {peak_info['average_daily']:.1f}")
            print(f"  - Total Days Analyzed: {peak_info['total_days']}")
        
        # Top 5 peak dates
        print(f"\n  Top 5 Peak Dates:")
        top_peaks = trend_analyzer.get_top_peak_dates(df, top_n=5)
        for i, row in top_peaks.iterrows():
            print(f"  {i+1}. {row['date']}: {row['count']} posts")
        
        # Generate trend visualizations
        daily_trend_chart = csv_file.replace('.csv', '_daily_trend.png')
        trend_analyzer.plot_daily_trend(df, daily_trend_chart)
        
        hourly_chart = csv_file.replace('.csv', '_hourly_pattern.png')
        trend_analyzer.plot_hourly_pattern(df, hourly_chart)
        
        weekly_chart = csv_file.replace('.csv', '_weekly_pattern.png')
        trend_analyzer.plot_weekly_pattern(df, weekly_chart)
        
        sentiment_trend_chart = csv_file.replace('.csv', '_sentiment_trend.png')
        trend_analyzer.plot_sentiment_over_time(df, sentiment_trend_chart)
        
        # Save analyzed data
        analyzed_file = csv_file.replace(DATA_RAW_PATH, DATA_PROCESSED_PATH)
        analyzed_file = analyzed_file.replace('.csv', '_analyzed.csv')
        df.to_csv(analyzed_file, index=False, encoding='utf-8-sig')
        print(f"\n✓ Analyzed data saved to {analyzed_file}")
        
        print(f"\n{'='*60}")
        print("Analysis Complete!")
        print(f"{'='*60}\n")
        
        return analyzed_file
        
    except Exception as e:
        print(f"❌ Error during analysis: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def main():
    """Main function"""
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║     SOCIAL MEDIA CRAWLER & SENTIMENT ANALYZER           ║
    ║                                                          ║
    ║  Platforms: Twitter, Facebook, Instagram, TikTok        ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # Setup
    setup_directories()
    
    # Menu
    print("\nPilih Mode:")
    print("1. Crawl Data Baru")
    print("2. Analisis Data yang Sudah Ada")
    print("3. Crawl + Analisis (Full Process)")
    print("0. Exit")
    
    choice = input("\nPilihan Anda (0-3): ").strip()
    
    if choice == '0':
        print("Terima kasih!")
        return
    
    elif choice == '1':
        # Crawl mode
        print("\nPlatform yang tersedia:")
        print("1. Twitter")
        print("2. Facebook")
        print("3. Instagram")
        print("4. TikTok")
        
        platform_choice = input("\nPilih platform (1-4): ").strip()
        platforms = {'1': 'twitter', '2': 'facebook', '3': 'instagram', '4': 'tiktok'}
        
        if platform_choice not in platforms:
            print("❌ Pilihan tidak valid")
            return
        
        platform = platforms[platform_choice]
        keyword = input("Masukkan keyword/hashtag: ").strip()
        max_posts = input("Jumlah maksimal post (default 50): ").strip()
        max_posts = int(max_posts) if max_posts.isdigit() else 50
        
        csv_file = crawl_social_media(platform, keyword, max_posts)
        
        if csv_file:
            print(f"\n✓ Crawling selesai! Data disimpan di: {csv_file}")
            
            # Tanya apakah ingin langsung analisis
            analyze_now = input("\nAnalisis data sekarang? (y/n): ").strip().lower()
            if analyze_now == 'y':
                analyze_data(csv_file)
        else:
            print("\n❌ Crawling gagal")
    
    elif choice == '2':
        # Analysis mode
        print("\nMasukkan path file CSV yang ingin dianalisis:")
        csv_file = input("Path file: ").strip()
        
        if not os.path.exists(csv_file):
            print(f"❌ File tidak ditemukan: {csv_file}")
            return
        
        print("\nPilih metode analisis sentimen:")
        print("1. IndoBERT (AI - Lebih akurat, butuh waktu lebih lama)")
        print("2. Lexicon-based (Cepat, akurasi standard)")
        method_choice = input("Pilihan (1/2, default: 1): ").strip() or '1'
        
        use_indobert = (method_choice == '1')
        
        language = input("Bahasa (indonesian/english, default: indonesian): ").strip()
        language = language if language in ['indonesian', 'english'] else 'indonesian'
        
        analyze_data(csv_file, language, use_indobert)
    
    elif choice == '3':
        # Full process
        print("\nPlatform yang tersedia:")
        print("1. Twitter")
        print("2. Facebook")
        print("3. Instagram")
        print("4. TikTok")
        
        platform_choice = input("\nPilih platform (1-4): ").strip()
        platforms = {'1': 'twitter', '2': 'facebook', '3': 'instagram', '4': 'tiktok'}
        
        if platform_choice not in platforms:
            print("❌ Pilihan tidak valid")
            return
        
        platform = platforms[platform_choice]
        keyword = input("Masukkan keyword/hashtag: ").strip()
        max_posts = input("Jumlah maksimal post (default 50): ").strip()
        max_posts = int(max_posts) if max_posts.isdigit() else 50
        
        print("\nPilih metode analisis sentimen:")
        print("1. IndoBERT (AI - Lebih akurat, butuh waktu lebih lama)")
        print("2. Lexicon-based (Cepat, akurasi standard)")
        method_choice = input("Pilihan (1/2, default: 1): ").strip() or '1'
        
        use_indobert = (method_choice == '1')
        
        language = input("Bahasa (indonesian/english, default: indonesian): ").strip()
        language = language if language in ['indonesian', 'english'] else 'indonesian'
        
        # Crawl
        csv_file = crawl_social_media(platform, keyword, max_posts)
        
        # Analyze
        if csv_file:
            analyze_data(csv_file, language, use_indobert)
        else:
            print("\n❌ Proses gagal")
    
    else:
        print("❌ Pilihan tidak valid")

if __name__ == "__main__":
    main()