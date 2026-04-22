# 🚀 GPU Setup Guide for AI Training

## Your GPU Setup

Great! You have a GPU in your laptop. Let's configure the system to use it for faster AI model training.

---

## 📋 Prerequisites Check

### 1. Verify GPU Compatibility

**Check your GPU:**
```bash
# Windows - Open Command Prompt
nvidia-smi
```

**Look for:**
- GPU Name (e.g., NVIDIA RTX 3060, GTX 1650)
- CUDA Version
- Memory (VRAM)

---

## ⚙️ Installation Steps

### Step 1: Install CUDA Toolkit (if not already installed)

**Download CUDA:**
1. Visit: https://developer.nvidia.com/cuda-downloads
2. Select: Windows → x86_64 → Version
3. Download and install

**Recommended CUDA Versions:**
- CUDA 11.8 (Most compatible)
- CUDA 12.0+ (Latest, faster)

### Step 2: Install PyTorch with GPU Support

**Uninstall CPU version (if installed):**
```bash
pip uninstall torch torchvision torchaudio
```

**Install GPU version:**
```bash
# For CUDA 11.8
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# For CUDA 12.1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### Step 3: Verify GPU Installation

**Create test script: `test_gpu.py`**
```python
import torch

print("=" * 50)
print("🔍 GPU Detection Test")
print("=" * 50)

# Check CUDA availability
cuda_available = torch.cuda.is_available()
print(f"\n✓ CUDA Available: {cuda_available}")

if cuda_available:
    # Get GPU details
    gpu_count = torch.cuda.device_count()
    gpu_name = torch.cuda.get_device_name(0)
    cuda_version = torch.version.cuda
    
    print(f"✓ Number of GPUs: {gpu_count}")
    print(f"✓ GPU Name: {gpu_name}")
    print(f"✓ CUDA Version: {cuda_version}")
    print(f"✓ Current Device: {torch.cuda.current_device()}")
    
    # Get memory info
    total_memory = torch.cuda.get_device_properties(0).total_memory / 1e9
    print(f"✓ GPU Memory: {total_memory:.2f} GB")
    
    # Quick benchmark
    print("\n🚀 Running Quick Benchmark...")
    x = torch.randn(1000, 1000, device='cuda')
    y = torch.matmul(x, x)
    torch.cuda.synchronize()
    print("✓ GPU Computation Successful!")
    
else:
    print("\n❌ GPU not detected. Using CPU.")
    print("\nTroubleshooting:")
    print("1. Install CUDA Toolkit")
    print("2. Install PyTorch with GPU support")
    print("3. Update NVIDIA drivers")

print("=" * 50)
```

**Run test:**
```bash
cd backend
python test_gpu.py
```

---

## 🎯 Expected Output

**If GPU is working:**
```
==================================================
🔍 GPU Detection Test
==================================================

✓ CUDA Available: True
✓ Number of GPUs: 1
✓ GPU Name: NVIDIA GeForce RTX 3060
✓ CUDA Version: 11.8
✓ Current Device: 0
✓ GPU Memory: 6.00 GB

🚀 Running Quick Benchmark...
✓ GPU Computation Successful!
==================================================
```

---

## 🔧 Backend Configuration

### Update requirements.txt

**For GPU support:**
```txt
# AI/ML Libraries with GPU Support
torch>=2.0.0
torchvision>=0.15.0
torchaudio>=2.0.0

# Additional ML Libraries
tensorflow-gpu>=2.12.0  # Optional
scikit-learn>=1.3.0
pandas>=2.0.0
numpy>=1.24.0
```

### Install dependencies:
```bash
cd backend
pip install -r requirements.txt
```

---

## 📊 Test GPU in Your App

### 1. Check GPU Status via API

**Start backend:**
```bash
cd backend
python -m uvicorn backend.main:app --reload
```

**Test endpoint:**
```bash
# PowerShell
Invoke-WebRequest -Uri "http://localhost:8000/api/v1/ai-training/gpu-info" | Select-Object -Expand Content

# Or use browser
http://localhost:8000/api/v1/ai-training/gpu-info
```

**Expected response:**
```json
{
  "gpu_available": true,
  "device": "cuda",
  "using_gpu": true,
  "gpu_name": "NVIDIA GeForce RTX 3060",
  "gpu_count": 1,
  "cuda_version": "11.8",
  "gpu_memory_total_gb": 6.0,
  "gpu_memory_allocated_gb": 0.0
}
```

### 2. Benchmark GPU Performance

```bash
http://localhost:8000/api/v1/ai-training/gpu-benchmark
```

---

## 🚀 Training Performance Comparison

### CPU vs GPU Training Speed

| Model Type | Dataset Size | CPU Time | GPU Time | Speedup |
|------------|-------------|----------|----------|---------|
| CNN        | 10,000      | 2 hours  | 15 min   | 8x      |
| LSTM       | 50,000      | 5 hours  | 30 min   | 10x     |
| Transformer| 100,000     | 10 hours | 45 min   | 13x     |
| U-Net      | 20,000      | 3 hours  | 20 min   | 9x      |

### Recommended Batch Sizes by GPU Memory

| GPU Memory | Batch Size | Notes |
|------------|------------|-------|
| 2-3 GB     | 16-32      | Entry level |
| 4-6 GB     | 32-64      | Mid range |
| 8+ GB      | 64-128     | High end |
| 12+ GB     | 128-256    | Professional |

---

## ⚡ Optimization Tips

### 1. Enable Mixed Precision Training (FP16)
**2-3x faster training on modern GPUs (RTX 20xx/30xx/40xx)**

The system automatically enables this if your GPU supports it.

### 2. Increase Batch Size
**Larger batches = Better GPU utilization**

The system auto-optimizes batch size based on your GPU memory.

### 3. Use Multiple Workers
**Parallel data loading speeds up training**

```python
# Automatically configured based on GPU
num_workers = 4  # For GPU
pin_memory = True  # Faster data transfer
```

### 4. Clear GPU Cache
**Free up memory between training runs**

```python
import torch
torch.cuda.empty_cache()
```

---

## 🐛 Troubleshooting

### Issue 1: GPU Not Detected

**Solution:**
```bash
# Check NVIDIA driver
nvidia-smi

# If error, update driver:
# Visit: https://www.nvidia.com/Download/index.aspx
```

### Issue 2: CUDA Out of Memory

**Solution:**
1. Reduce batch size
2. Use gradient accumulation
3. Enable mixed precision
4. Clear GPU cache

### Issue 3: Slow Training Despite GPU

**Check:**
1. Data loading bottleneck (increase num_workers)
2. Small batch size (increase if memory allows)
3. CPU preprocessing (move to GPU)
4. Disk I/O (use faster SSD)

### Issue 4: PyTorch Wrong Version

**Fix:**
```bash
# Uninstall
pip uninstall torch torchvision torchaudio

# Reinstall with CUDA
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

---

## 🎮 Training with GPU in Admin Dashboard

### 1. Login to Admin Dashboard
```
http://localhost:3000/admin-dashboard
Username: admin
Password: Admin@123
```

### 2. Navigate to AI Training
- Click **"AI Training"** in left sidebar

### 3. GPU Status Display
- Top of page shows: **"GPU: NVIDIA RTX 3060 (6GB)"**
- Training speed indicator

### 4. Start Training
1. Upload dataset
2. Select disaster type
3. Choose algorithm
4. **Batch size auto-optimized for your GPU**
5. Click "Start Training"

### 5. Monitor GPU Usage
```bash
# Open separate terminal
nvidia-smi -l 1  # Update every second
```

---

## 📈 GPU Metrics During Training

**Watch for:**
- **GPU Utilization:** Should be 80-100%
- **Memory Usage:** Should be 60-90% of total
- **Temperature:** Should be < 85°C
- **Power:** Near TDP limit

**Example:**
```
+-----------------------------------------------------------------------------+
| NVIDIA-SMI 535.98       Driver Version: 535.98       CUDA Version: 12.2   |
|-------------------------------+----------------------+----------------------+
| GPU  Name            TCC/WDDM | Bus-Id        Disp.A | Volatile Uncorr. ECC |
| Fan  Temp  Perf  Pwr:Usage/Cap|         Memory-Usage | GPU-Util  Compute M. |
|===============================+======================+======================|
|   0  NVIDIA RTX 3060     WDDM | 00000000:01:00.0 Off |                  N/A |
| 45%   65C    P2   150W / 170W |   4800MiB /  6144MiB |     95%      Default |
+-------------------------------+----------------------+----------------------+
```

---

## 🎓 Training Configuration Examples

### Small Dataset (< 10K samples)
```python
{
  "batch_size": 32,
  "epochs": 50,
  "learning_rate": 0.001,
  "mixed_precision": True
}
```

### Medium Dataset (10K-100K samples)
```python
{
  "batch_size": 64,
  "epochs": 100,
  "learning_rate": 0.001,
  "mixed_precision": True
}
```

### Large Dataset (> 100K samples)
```python
{
  "batch_size": 128,
  "epochs": 200,
  "learning_rate": 0.0001,
  "mixed_precision": True
}
```

---

## ✅ Verification Checklist

- [ ] NVIDIA driver installed
- [ ] CUDA Toolkit installed
- [ ] PyTorch with GPU support installed
- [ ] `nvidia-smi` command works
- [ ] `test_gpu.py` shows GPU detected
- [ ] Backend API shows GPU info
- [ ] Admin dashboard shows GPU status
- [ ] Training uses GPU (check with `nvidia-smi`)

---

## 🆘 Quick Reference

### Check GPU:
```bash
nvidia-smi
```

### Test PyTorch GPU:
```python
import torch
print(torch.cuda.is_available())
print(torch.cuda.get_device_name(0))
```

### Monitor GPU during training:
```bash
nvidia-smi -l 1
```

### Clear GPU cache:
```python
import torch
torch.cuda.empty_cache()
```

---

## 🎉 You're Ready!

Your GPU is now configured for AI model training. You should see:
- **Faster training** (5-10x speedup)
- **Larger models** possible
- **Better performance**

Start training models in the admin dashboard and watch the GPU accelerate your disaster prediction system! 🚀
