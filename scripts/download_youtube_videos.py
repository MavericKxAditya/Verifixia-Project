#!/usr/bin/env python3
"""
Download videos from YouTube for deepfake dataset creation
Useful for collecting real videos for training
"""

import os
import sys
import subprocess
from pathlib import Path
import argparse
from tqdm import tqdm


class YouTubeVideoDownloader:
    """Download videos from YouTube"""
    
    def __init__(self, data_dir="../../DATA"):
        self.data_dir = Path(data_dir)
        self.real_dir = self.data_dir / "Real"
        self.fake_dir = self.data_dir / "Fake"
        
        # Create directories
        self.data_dir.mkdir(exist_ok=True)
        self.real_dir.mkdir(exist_ok=True)
        self.fake_dir.mkdir(exist_ok=True)
    
    def check_requirements(self):
        """Check if yt-dlp is installed"""
        try:
            import yt_dlp
            return True
        except ImportError:
            print("✗ yt-dlp not installed")
            print("\nInstall with:")
            print("  pip install yt-dlp")
            return False
    
    def download_video(self, url, output_dir, max_duration=10):
        """Download video from URL"""
        try:
            import yt_dlp
            
            # Configure yt-dlp options
            ydl_opts = {
                'format': 'best[ext=mp4]/best',
                'outtmpl': str(output_dir / '%(title)s.%(ext)s'),
                'quiet': False,
                'no_warnings': False,
                'postprocessors': [{
                    'key': 'FFmpegVideoConverter',
                    'prefixes': ['ffmpeg', 'ffmpeg.exe'],
                    'args': ['-vf', f'fps=30'],
                }],
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                print(f"Downloading from: {url}")
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
                print(f"✓ Downloaded: {filename}")
                return True
        
        except Exception as e:
            print(f"✗ Error downloading video: {e}")
            return False
    
    def batch_download(self, urls, category='real'):
        """Download multiple videos"""
        if category.lower() == 'real':
            output_dir = self.real_dir
        else:
            output_dir = self.fake_dir
        
        output_dir.mkdir(exist_ok=True)
        
        print(f"\n📥 Downloading {len(urls)} videos to {output_dir}/")
        
        for i, url in enumerate(urls, 1):
            print(f"\n[{i}/{len(urls)}] Processing: {url}")
            self.download_video(url, output_dir)


def main():
    parser = argparse.ArgumentParser(
        description='Download videos from YouTube for dataset creation'
    )
    parser.add_argument('--url', type=str,
                       help='Single video URL to download')
    parser.add_argument('--category', type=str, choices=['real', 'fake'], default='real',
                       help='Category: real or fake')
    parser.add_argument('--file', type=str,
                       help='File containing list of URLs (one per line)')
    parser.add_argument('--install', action='store_true',
                       help='Install required dependencies')
    
    args = parser.parse_args()
    
    # Install dependencies if requested
    if args.install:
        print("Installing yt-dlp...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'yt-dlp', '-q'])
        print("✓ yt-dlp installed")
        return
    
    downloader = YouTubeVideoDownloader()
    
    # Check if yt-dlp is installed
    if not downloader.check_requirements():
        print("\n💡 Install with: pip install yt-dlp")
        sys.exit(1)
    
    if args.url:
        downloader.download_video(args.url, 
                                  downloader.real_dir if args.category == 'real' else downloader.fake_dir)
    
    elif args.file:
        if not Path(args.file).exists():
            print(f"✗ File not found: {args.file}")
            sys.exit(1)
        
        with open(args.file, 'r') as f:
            urls = [line.strip() for line in f if line.strip()]
        
        downloader.batch_download(urls, args.category)
    
    else:
        print("YouTube Video Downloader for Dataset Creation")
        print("=" * 60)
        print("\nUsage:")
        print("  python download_youtube_videos.py --url <YouTube_URL> [--category real|fake]")
        print("  python download_youtube_videos.py --file urls.txt [--category real|fake]")
        print("  python download_youtube_videos.py --install")
        print("\nExamples:")
        print("  # Download single video")
        print("  python download_youtube_videos.py --url https://www.youtube.com/watch?v=xxx --category real")
        print("\n  # Download from URL list")
        print("  python download_youtube_videos.py --file real_urls.txt --category real")
        print("\n  # Install dependencies")
        print("  python download_youtube_videos.py --install")
        
        print("\n" + "=" * 60)
        print("\n💡 To create a URL list file (urls.txt):")
        print("  1. Create a file with URLs, one per line:")
        print("     https://www.youtube.com/watch?v=video1")
        print("     https://www.youtube.com/watch?v=video2")
        print("     https://www.youtube.com/watch?v=video3")
        print("\n  2. Run: python download_youtube_videos.py --file urls.txt --category real")


if __name__ == "__main__":
    main()
