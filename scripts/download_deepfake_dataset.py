#!/usr/bin/env python3
"""
Deepfake Video Dataset Downloader
Downloads public deepfake datasets and organizes them for training
"""

import os
import sys
import requests
import json
from pathlib import Path
import zipfile
import tarfile
import shutil
from tqdm import tqdm
import argparse


class DatasetDownloader:
    """Download and organize deepfake video datasets"""
    
    def __init__(self, data_dir="../../DATA"):
        self.data_dir = Path(data_dir)
        self.real_dir = self.data_dir / "Real"
        self.fake_dir = self.data_dir / "Fake"
        
        # Create directories
        self.data_dir.mkdir(exist_ok=True)
        self.real_dir.mkdir(exist_ok=True)
        self.fake_dir.mkdir(exist_ok=True)
    
    def download_file(self, url, destination, chunk_size=8192):
        """Download file with progress bar"""
        try:
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            
            with open(destination, 'wb') as f:
                with tqdm(total=total_size, unit='B', unit_scale=True, desc=os.path.basename(destination)) as pbar:
                    for chunk in response.iter_content(chunk_size=chunk_size):
                        if chunk:
                            f.write(chunk)
                            pbar.update(len(chunk))
            
            return True
        except Exception as e:
            print(f"Error downloading {url}: {e}")
            return False
    
    def extract_archive(self, archive_path, extract_to):
        """Extract zip or tar archive"""
        try:
            if archive_path.endswith('.zip'):
                with zipfile.ZipFile(archive_path, 'r') as zip_ref:
                    zip_ref.extractall(extract_to)
            elif archive_path.endswith(('.tar.gz', '.tgz')):
                with tarfile.open(archive_path, 'r:gz') as tar_ref:
                    tar_ref.extractall(extract_to)
            elif archive_path.endswith(('.tar', '.tar.bz2')):
                with tarfile.open(archive_path, 'r') as tar_ref:
                    tar_ref.extractall(extract_to)
            return True
        except Exception as e:
            print(f"Error extracting {archive_path}: {e}")
            return False
    
    def download_sample_videos(self):
        """Download sample deepfake and real videos from public sources"""
        print("=" * 70)
        print("DOWNLOADING SAMPLE DEEPFAKE DATASET")
        print("=" * 70)
        
        # Sample real and fake video sources
        sample_videos = {
            'real': [
                {
                    'name': 'sample_real_1.mp4',
                    'url': 'https://commondatastorage.googleapis.com/gtv-videos-library/sample/ForBiggerBlazes.mp4',
                    'type': 'real'
                },
                {
                    'name': 'sample_real_2.mp4',
                    'url': 'https://commondatastorage.googleapis.com/gtv-videos-library/sample/ForBiggerEscapes.mp4',
                    'type': 'real'
                }
            ],
            'fake': [
                # Note: These are placeholder URLs - replace with actual deepfake datasets
                {
                    'name': 'sample_fake_1.mp4',
                    'url': 'https://media.githubusercontent.com/media/deepfakes/faceswap/master/assets/faceswap-logo.png',
                    'type': 'fake',
                    'note': 'Placeholder - replace with actual deepfake video'
                }
            ]
        }
        
        # Download real videos
        print("\n📥 Downloading Real Videos...")
        for video in sample_videos['real']:
            destination = self.real_dir / video['name']
            if destination.exists():
                print(f"✓ {video['name']} already exists")
                continue
            
            print(f"\nDownloading: {video['name']}")
            if self.download_file(video['url'], str(destination)):
                print(f"✓ Downloaded to {destination}")
            else:
                print(f"✗ Failed to download {video['name']}")
        
        # Download fake videos (if available)
        print("\n📥 Downloading Fake/Deepfake Videos...")
        for video in sample_videos['fake']:
            destination = self.fake_dir / video['name']
            if 'note' in video:
                print(f"\nℹ {video['note']}")
            
            if destination.exists():
                print(f"✓ {video['name']} already exists")
                continue
            
            print(f"\nDownloading: {video['name']}")
            if self.download_file(video['url'], str(destination)):
                print(f"✓ Downloaded to {destination}")
            else:
                print(f"✗ Failed to download {video['name']}")
    
    def create_sample_videos(self):
        """Create sample video files for testing"""
        print("\n" + "=" * 70)
        print("CREATING SAMPLE TEST VIDEOS")
        print("=" * 70)
        
        try:
            import cv2
            import numpy as np
            
            # Create sample real video
            real_video_path = self.real_dir / "sample_real_video.mp4"
            if not real_video_path.exists():
                print(f"\nCreating sample real video: {real_video_path}")
                self._create_video(real_video_path, label_text="REAL", color=(0, 255, 0))
                print(f"✓ Created: {real_video_path}")
            
            # Create sample fake video
            fake_video_path = self.fake_dir / "sample_fake_video.mp4"
            if not fake_video_path.exists():
                print(f"\nCreating sample fake video: {fake_video_path}")
                self._create_video(fake_video_path, label_text="FAKE", color=(0, 0, 255))
                print(f"✓ Created: {fake_video_path}")
            
            return True
        except ImportError:
            print("✗ OpenCV not available for video creation")
            print("  Install with: pip install opencv-python")
            return False
        except Exception as e:
            print(f"✗ Error creating sample videos: {e}")
            return False
    
    def _create_video(self, output_path, label_text="", color=(0, 255, 0), duration=5, fps=30):
        """Create a simple test video"""
        import cv2
        import numpy as np
        
        width, height = 640, 480
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
        
        total_frames = duration * fps
        
        for frame_num in range(total_frames):
            # Create frame
            frame = np.zeros((height, width, 3), dtype=np.uint8)
            
            # Add gradient background
            for i in range(height):
                frame[i, :] = [
                    int(255 * (1 - i / height)),
                    int(128 * (i / height)),
                    int(100 + 155 * (i / height))
                ]
            
            # Add text
            cv2.putText(frame, label_text, (100, 150), cv2.FONT_HERSHEY_SIMPLEX, 
                       3, color, 5)
            cv2.putText(frame, f"Frame: {frame_num + 1}/{total_frames}", (100, 300), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            
            # Add timestamp
            cv2.putText(frame, f"{frame_num / fps:.1f}s", (100, 450), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
            
            out.write(frame)
        
        out.release()
    
    def list_videos(self):
        """List downloaded videos"""
        print("\n" + "=" * 70)
        print("DATASET STATUS")
        print("=" * 70)
        
        real_videos = list(self.real_dir.glob('*.mp4')) + list(self.real_dir.glob('*.mov'))
        fake_videos = list(self.fake_dir.glob('*.mp4')) + list(self.fake_dir.glob('*.mov'))
        
        print(f"\n📁 Real Videos: {len(real_videos)}")
        for video in real_videos:
            size_mb = video.stat().st_size / (1024 * 1024)
            print(f"  - {video.name} ({size_mb:.1f} MB)")
        
        print(f"\n📁 Fake Videos: {len(fake_videos)}")
        for video in fake_videos:
            size_mb = video.stat().st_size / (1024 * 1024)
            print(f"  - {video.name} ({size_mb:.1f} MB)")
        
        print(f"\n📊 Total: {len(real_videos) + len(fake_videos)} videos")
        print(f"   Ready for training: {'✓' if len(real_videos) > 0 and len(fake_videos) > 0 else '✗'}")
        
        return len(real_videos), len(fake_videos)


def create_instructions():
    """Print instructions for manual dataset collection"""
    print("\n" + "=" * 70)
    print("MANUAL DATASET COLLECTION - ALTERNATIVE METHODS")
    print("=" * 70)
    
    instructions = """
OPTION 1: Public Deepfake Datasets
──────────────────────────────────

1. FaceForensics++ (Recommended)
   - Website: http://kaldir.vc.in.tum.de/faceforensics/
   - Download: High-quality deepfake videos
   - License: CC-BY-NC (research only)

2. DFDC (Deepfake Detection Challenge)
   - Website: https://www.deepfakedetectionchallenge.org/
   - Download: Large-scale dataset
   - License: Various

3. Celeb-DF
   - Website: https://www.cs.albany.edu/~lsw/celeb-df.html
   - Download: High-quality deepfakes
   - License: Research purposes

4. DeeperForensics-1.0
   - Website: https://github.com/endymecy/DeeperForensics-1.0
   - Download: Challenging deepfake videos
   - License: CC-BY-NC-SA


OPTION 2: Create Your Own Dataset
──────────────────────────────────

1. Real Videos
   - Record videos of yourself or others (with permission)
   - Use YouTube videos (original content)
   - Find Creative Commons licensed videos

2. Fake Videos
   - Use FaceSwap (https://github.com/deepfakes/faceswap)
   - Use DeepFaceLab (https://github.com/iperov/DeepFaceLab)
   - Use online deepfake generators (for research)


OPTION 3: Use Existing Video Files
───────────────────────────────────

Simply place your videos in:
  DATA/
  ├── Real/
  │   ├── video1.mp4
  │   ├── video2.mov
  │   └── ...
  └── Fake/
      ├── fake1.mp4
      ├── fake2.mp4
      └── ...


OPTION 4: Download Sample Videos (Recommended for Testing)
───────────────────────────────────────────────────────────

Run:
  python download_deepfake_dataset.py --create-samples

This creates sample test videos for quick training validation.


TIPS FOR DATASET COLLECTION
───────────────────────────

✓ Balance: Equal number of real and fake videos
✓ Diversity: Include different people, lighting, angles
✓ Quality: High resolution (480p minimum, 720p+ recommended)
✓ Duration: 2-10 seconds per video
✓ Quantity: Start with 10 videos each, scale to 50+ for production

Once you have videos in DATA/Real/ and DATA/Fake/, train with:
  python train_video.py --config config_video.yaml
"""
    
    print(instructions)


def main():
    parser = argparse.ArgumentParser(
        description='Download and organize deepfake datasets for training'
    )
    parser.add_argument('--create-samples', action='store_true',
                       help='Create sample test videos')
    parser.add_argument('--download', action='store_true',
                       help='Download sample videos from public sources')
    parser.add_argument('--list', action='store_true',
                       help='List downloaded videos')
    parser.add_argument('--info', action='store_true',
                       help='Show dataset collection information')
    
    args = parser.parse_args()
    
    downloader = DatasetDownloader()
    
    print("\n╔══════════════════════════════════════════════════════════════════╗")
    print("║        DEEPFAKE DATASET DOWNLOADER & ORGANIZER                 ║")
    print("╚══════════════════════════════════════════════════════════════════╝")
    
    if args.create_samples:
        downloader.create_sample_videos()
        downloader.list_videos()
        print("\n✓ Sample videos created successfully!")
        print("\nNext step: Train the model")
        print("  cd Backend/pytorch")
        print("  python train_video.py --config config_video.yaml")
    
    elif args.download:
        downloader.download_sample_videos()
        downloader.list_videos()
    
    elif args.list:
        downloader.list_videos()
    
    elif args.info:
        create_instructions()
    
    else:
        # Default: Show menu
        print("\n📊 DATASET MANAGEMENT")
        print("─" * 70)
        print("\nUsage:")
        print("  python download_deepfake_dataset.py [option]")
        print("\nOptions:")
        print("  --create-samples    Create sample test videos (recommended)")
        print("  --download         Download videos from public sources")
        print("  --list             List downloaded videos")
        print("  --info             Show dataset collection guide")
        print("\nExamples:")
        print("  python download_deepfake_dataset.py --create-samples")
        print("  python download_deepfake_dataset.py --list")
        print("  python download_deepfake_dataset.py --info")
        
        # Show current status
        print("\n" + "─" * 70)
        create_instructions()


if __name__ == "__main__":
    main()
