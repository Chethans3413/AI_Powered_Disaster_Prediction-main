"""
Quick GPU Detection Test
Run this to verify your GPU is working with PyTorch
"""

import sys

print("=" * 60)
print("🔍 GPU Detection Test for Disaster Prediction System")
print("=" * 60)

# Test 1: Check if PyTorch is installed
print("\n[1/4] Checking PyTorch installation...")
try:
    import torch
    print(f"✓ PyTorch version: {torch.__version__}")
except ImportError:
    print("❌ PyTorch not installed!")
    print("\nInstall with:")
    print("pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118")
    sys.exit(1)

# Test 2: Check CUDA availability
print("\n[2/4] Checking CUDA availability...")
cuda_available = torch.cuda.is_available()
print(f"✓ CUDA Available: {cuda_available}")

if not cuda_available:
    print("\n⚠️  GPU not detected!")
    print("\nPossible reasons:")
    print("1. NVIDIA driver not installed")
    print("2. CUDA Toolkit not installed")
    print("3. PyTorch CPU version installed (need GPU version)")
    print("\nSee GPU_SETUP_GUIDE.md for setup instructions")
    print("\n💡 System will use CPU for training (slower)")
else:
    # Test 3: Get GPU details
    print("\n[3/4] Getting GPU details...")
    try:
        gpu_count = torch.cuda.device_count()
        print(f"✓ Number of GPUs: {gpu_count}")
        
        for i in range(gpu_count):
            gpu_name = torch.cuda.get_device_name(i)
            gpu_memory = torch.cuda.get_device_properties(i).total_memory / 1e9
            compute_capability = torch.cuda.get_device_capability(i)
            
            print(f"\n  GPU {i}: {gpu_name}")
            print(f"  Memory: {gpu_memory:.2f} GB")
            print(f"  Compute Capability: {compute_capability[0]}.{compute_capability[1]}")
        
        cuda_version = torch.version.cuda
        print(f"\n✓ CUDA Version: {cuda_version}")
        
        # Test 4: Run quick benchmark
        print("\n[4/4] Running GPU benchmark...")
        
        # Create test tensors
        size = 1000
        x = torch.randn(size, size, device='cuda')
        y = torch.randn(size, size, device='cuda')
        
        # Warm up
        _ = torch.matmul(x, y)
        torch.cuda.synchronize()
        
        # Benchmark
        import time
        start = time.time()
        for _ in range(100):
            z = torch.matmul(x, y)
        torch.cuda.synchronize()
        end = time.time()
        
        elapsed = end - start
        ops_per_sec = 100 / elapsed
        
        print(f"✓ Benchmark completed!")
        print(f"  Matrix operations/sec: {ops_per_sec:.2f}")
        print(f"  Time for 100 ops: {elapsed:.3f}s")
        
        # Memory info
        allocated = torch.cuda.memory_allocated(0) / 1e9
        cached = torch.cuda.memory_reserved(0) / 1e9
        
        print(f"\n📊 Memory Usage:")
        print(f"  Allocated: {allocated:.3f} GB")
        print(f"  Cached: {cached:.3f} GB")
        
    except Exception as e:
        print(f"❌ Error during GPU test: {e}")

# Test 5: Check training readiness
print("\n" + "=" * 60)
print("🎯 Training Readiness Summary")
print("=" * 60)

if cuda_available:
    print("\n✅ Your system is ready for GPU-accelerated training!")
    print(f"\n🚀 Expected speedup: 5-10x faster than CPU")
    print(f"💡 Recommended batch size: {32 if gpu_memory < 6 else 64 if gpu_memory < 8 else 128}")
    print(f"⚡ Mixed precision: {'Available' if compute_capability[0] >= 7 else 'Not available'}")
    
    print("\n📝 Next steps:")
    print("1. Start backend: python -m uvicorn backend.main:app --reload")
    print("2. Check GPU info: http://localhost:8000/api/v1/ai-training/gpu-info")
    print("3. Login to admin dashboard")
    print("4. Navigate to AI Training")
    print("5. Start training with GPU acceleration!")
else:
    print("\n⚠️  GPU not detected - will use CPU for training")
    print("\n📝 To enable GPU:")
    print("1. Read GPU_SETUP_GUIDE.md")
    print("2. Install CUDA Toolkit")
    print("3. Install PyTorch with GPU support")
    print("4. Run this test again")

print("\n" + "=" * 60)
print("✓ Test completed!")
print("=" * 60 + "\n")
