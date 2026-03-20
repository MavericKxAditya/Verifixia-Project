# 🎬 Dataset Download & Collection - Complete Guide

## 📥 What's Been Created

I've created a complete suite of tools for downloading and managing your deepfake detection dataset:

### 1. **Interactive Dataset Setup Wizard** ✨
   - **File:** `Backend/pytorch/dataset_setup.py`
   - **Usage:** `python dataset_setup.py`
   - **Purpose:** User-friendly menu to guide dataset collection
   - **Features:**
     - Create sample videos for testing
     - Download from YouTube
     - Manual collection instructions
     - Check dataset status
     - Tips & best practices

### 2. **Automated Dataset Downloader**
   - **File:** `scripts/download_deepfake_dataset.py`
   - **Commands:**
     ```bash
     python download_deepfake_dataset.py --create-samples
     python download_deepfake_dataset.py --download
     python download_deepfake_dataset.py --list
     python download_deepfake_dataset.py --info
     ```

### 3. **YouTube Video Downloader**
   - **File:** `scripts/download_youtube_videos.py`
   - **Install:** `pip install yt-dlp`
   - **Commands:**
     ```bash
     # Single video
     python download_youtube_videos.py --url "https://..." --category real
     
     # Batch download
     python download_youtube_videos.py --file urls.txt --category real
     ```

### 4. **Video Training Script**
   - **File:** `Backend/pytorch/train_video.py`
   - **Usage:** `python train_video.py --config config_video.yaml`
   - **Features:**
     - Automatic frame extraction from videos
     - Temporal modeling with LSTM
     - Automatic model saving
     - Early stopping

---

## ✅ Status: Sample Videos Created Successfully!

Your sample dataset is ready:
- ✓ `DATA/Real/sample_real_video.mp4` (0.4 MB)
- ✓ `DATA/Fake/sample_fake_video.mp4` (0.4 MB)

**Ready for:** Immediate training to test the system!

---

## 🚀 Quick Start Options

### Option A: Train Immediately with Sample Videos (2 minutes)

```bash
cd Backend/pytorch
python train_video.py --config config_video.yaml
```

The model will train on the 2 sample videos. Perfect for testing!

---

### Option B: Add More Sample Videos (5-10 minutes)

Create additional test videos:
```bash
cd Backend/pytorch
python ../../scripts/download_deepfake_dataset.py --create-samples
```

Run multiple times to generate more samples.

---

### Option C: Download from YouTube (15-30 minutes)

**Step 1: Install tool**
```bash
pip install yt-dlp
```

**Step 2: Download videos**
```bash
cd scripts

# Download real face videos
python download_youtube_videos.py --url "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --category real
python download_youtube_videos.py --url "https://www.youtube.com/watch?v=VIDEO_ID_2" --category real
python download_youtube_videos.py --url "https://www.youtube.com/watch?v=VIDEO_ID_3" --category real

# Downloads go to: DATA/Real/
```

**Step 3: Create your own deepfakes**
- Use FaceSwap (https://github.com/deepfakes/faceswap)
- Or find deepfakes online from research sources
- Place in: `DATA/Fake/`

**Step 4: Train**
```bash
cd Backend/pytorch
python train_video.py --config config_video.yaml
```

---

### Option D: Download Public Datasets (1-2 hours)

Large high-quality datasets available:

| Dataset | URL | Steps |
|---------|-----|-------|
| **Celeb-DF** | https://www.cs.alberta.edu/~lsw/celeb-df.html | 1. Download 2. Extract to DATA/ 3. Organize to Real/Fake 4. Train |
| **DFDC** | https://www.deepfakedetectionchallenge.org/ | 1. Register 2. Download 3. Extract 4. Organize 5. Train |
| **FaceForensics++** | http://kaldir.vc.in.tum.de/faceforensics/ | 1. Request access 2. Download 3. Extract 4. Organize 5. Train |

---

## 📁 Dataset Directory Structure

Your videos should be organized as:

```
Verifixia/
└── DATA/
    ├── Real/                      # Real person videos
    │   ├── sample_real_video.mp4  # ✓ Already created
    │   ├── your_video1.mp4
    │   ├── your_video2.mov
    │   └── ...
    └── Fake/                      # Deepfake videos
        ├── sample_fake_video.mp4  # ✓ Already created
        ├── deepfake1.mp4
        ├── deepfake2.mp4
        └── ...
```

---

## 🎯 Recommended Dataset Sizes

| Scenario | Real Videos | Fake Videos | Training Time | Quality |
|----------|------------|-------------|---------------|---------|
| Quick Test | 2 | 2 | 2-5 min | Poor (testing only) |
| Development | 10-20 | 10-20 | 10-30 min | Good |
| Production | 50-100 | 50-100 | 1-3 hours | Excellent |
| Research | 500+ | 500+ | 6+ hours | Expert-level |

---

## 📊 Available Commands by Use Case

### Just Want to Test Everything

```bash
# 1. Create samples (already done!)
python ../../scripts/download_deepfake_dataset.py --create-samples

# 2. Check what you have
python ../../scripts/download_deepfake_dataset.py --list

# 3. Train immediately
python train_video.py --config config_video.yaml
```

### Want to Download from YouTube

```bash
# Install tool
pip install yt-dlp

# Download videos
cd ../../../scripts
python download_youtube_videos.py --url "YOUTUBE_URL" --category real

# Return to pytorch folder  
cd ../../Backend/pytorch
python train_video.py --config config_video.yaml
```

### Want Interactive Menu

```bash
python dataset_setup.py
# Select options from menu
```

### Want to Check Dataset Status

```bash
python ../../scripts/download_deepfake_dataset.py --list
```

### Want Training Instructions

```bash
python ../../scripts/download_deepfake_dataset.py --info
```

### Want Full Guide

Read: `DATASET_QUICK_REFERENCE.md`
Read: `VIDEO_TRAINING_GUIDE.md`

---

## 🎥 Video Format Support

**Supported formats:**
- MP4 (.mp4)
- MOV (.mov)
- AVI (.avi)
- MKV (.mkv)
- WebM (.webm)
- FLV (.flv)
- WMV (.wmv)

**Recommended specs:**
- Resolution: 480p minimum, 720p+ recommended
- Duration: 2-30 seconds per video
- Framerate: 24, 30, or 60 fps
- Codec: H.264 (most compatible)

---

## ⚡ Quick Training Demo

Once you have videos, training is simple:

```bash
cd Backend/pytorch

# Train on all videos in DATA/Real/ and DATA/Fake/
python train_video.py --config config_video.yaml

# Watch output like:
# ============================================================
# Epoch 1/20
# Train Loss: 0.6932 | Train Acc: 0.5200
# Val Loss: 0.6891 | Val Acc: 0.5833
# ✓ Model saved: ../../models/video_deepfake.pth
# ============================================================
```

**Auto-saves best model to:** `models/video_deepfake.pth`

---

## 🛠️ Configuration

Edit `config_video.yaml` to adjust training:

```yaml
batch_size: 4                    # Lower if out of memory
num_frames_per_video: 10         # Frames extracted per video
learning_rate: 0.0001
num_epochs: 20                   # Max training iterations
augmentation:
  resize: 224                    # Frame resolution
```

---

## 📋 Workflow Summary

### Path 1: Fastest (2 minutes)
1. ✓ Sample videos already created
2. Run: `python train_video.py --config config_video.yaml`
3. Model trains on samples
4. See training in action!

### Path 2: Quick Test (15 minutes)
1. Download 5-10 videos from YouTube
2. Create some deepfakes manually
3. Place in DATA/Real/ and DATA/Fake/
4. Run: `python train_video.py --config config_video.yaml`
5. Model trains on real data

### Path 3: Good Results (1-2 hours)
1. Download or find 50+ real videos
2. Download or create 50+ deepfake videos  
3. Organize into DATA/Real/ and DATA/Fake/
4. Run: `python train_video.py --config config_video.yaml`
5. Model trains for 30-120 minutes
6. Get production-ready model!

---

## 💾 Storage Requirements

- Sample videos: ~0.8 MB
- 10 videos per category: ~50-100 MB
- 50 videos per category: ~250-500 MB
- 100+ videos per category: ~500+ MB

Videos are stored in `DATA/` directory. Original files are kept after downloading.

---

## 🔒 Ethics & Legal

✓ **Do:**
- Use videos you have permission to use
- Attribute sources properly
- Use for research only
- Respect copyright and privacy

✗ **Don't:**
- Create non-consensual deepfakes
- Use copyrighted material without permission
- Violate local deepfake laws
- Create harmful deepfakes

---

## 🆘 Troubleshooting

**Problem:** Sample videos not created
- Check: `ls DATA/Real/` and `ls DATA/Fake/`
- If empty, run: `python ../../scripts/download_deepfake_dataset.py --create-samples`

**Problem:** Can't download from YouTube
- Install: `pip install yt-dlp`
- Check: Internet connection
- Try: Different video URL

**Problem:** Training is slow
- Reduce: `num_frames_per_video: 5` (from 10)
- Reduce: `batch_size: 2` (from 4)
- Use: GPU if available
- Start: With fewer videos (5-10)

**Problem:** Out of memory (OOM)
- Reduce: `batch_size: 2` or `1`
- Reduce: `num_frames_per_video: 5`
- Use: Smaller videos (< 10 MB each)

---

## 📚 Full Documentation

Detailed guides available:
- `DATASET_QUICK_REFERENCE.md` - Quick commands
- `VIDEO_TRAINING_GUIDE.md` - Training details
- `dataset_setup.py --help` - Interactive menu
- `train_video.py --help` - Training options

---

## ✨ Next Steps

**Choose one and run:**

```bash
# Quick: Use sample videos
cd Backend/pytorch
python train_video.py --config config_video.yaml

# Easy: Download from YouTube, then train
pip install yt-dlp
cd scripts
python download_youtube_videos.py --url "https://..." --category real
cd ../Backend/pytorch
python train_video.py --config config_video.yaml

# Interactive: Menu-driven collection
cd Backend/pytorch
python dataset_setup.py
```

---

## 🎉 Summary

You now have:
1. ✓ Sample videos for immediate testing
2. ✓ Tools to download more videos
3. ✓ Full training pipeline ready
4. ✓ Configuration for optimization
5. ✓ Documentation and guides

**Start training now or add more data - your choice!**

Questions? Check the guides or run: `python dataset_setup.py`
