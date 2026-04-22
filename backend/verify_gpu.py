"""
GPU Verification Script
Checks if NVIDIA GPU is properly detected by PyTorch and TensorFlow
"""

import sys

print("=" * 60)
print("🔍 GPU Detection and Verification")
print("=" * 60)
print()

# Check PyTorch
print("📦 PyTorch GPU Support:")
print("-" * 60)
try:
    import torch
    print(f"✅ PyTorch installed: {torch.__version__}")
    print(f"   CUDA Available: {torch.cuda.is_available()}")
    
    if torch.cuda.is_available():
        print(f"   CUDA Version: {torch.version.cuda}")
        print(f"   GPU Count: {torch.cuda.device_count()}")
        for i in range(torch.cuda.device_count()):
            props = torch.cuda.get_device_properties(i)
            print(f"   GPU {i}: {torch.cuda.get_device_name(i)}")
            print(f"      Memory: {props.total_memory / 1e9:.2f} GB")
            print(f"      Compute Capability: {props.major}.{props.minor}")
    else:
        print("   ⚠️  CUDA not available. GPU training will not work.")
        print("   Possible reasons:")
        print("      - PyTorch CPU-only version installed")
        print("      - NVIDIA drivers not installed")
        print("      - CUDA not properly configured")
except ImportError:
    print("❌ PyTorch not installed")
except Exception as e:
    print(f"❌ Error checking PyTorch: {e}")

print()

# Check TensorFlow
print("📦 TensorFlow GPU Support:")
print("-" * 60)
try:
    import tensorflow as tf
    print(f"✅ TensorFlow installed: {tf.__version__}")
    
    # Hide TF warnings
    import os
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
    
    gpus = tf.config.list_physical_devices('GPU')
    print(f"   GPU Devices Found: {len(gpus)}")
    
    if gpus:
        for gpu in gpus:
            print(f"   GPU: {gpu.name}")
            # Try to get GPU details
            try:
                gpu_details = tf.config.experimental.get_device_details(gpu)
                print(f"      Details: {gpu_details}")
            except:
                pass
    else:
        print("   ⚠️  No GPU devices found. TensorFlow will use CPU.")
        print("   Possible reasons:")
        print("      - TensorFlow CPU-only version installed")
        print("      - NVIDIA drivers not installed")
        print("      - CUDA/cuDNN not properly configured")
        
except ImportError:
    print("❌ TensorFlow not installed")
except Exception as e:
    print(f"❌ Error checking TensorFlow: {e}")

print()

# Check NVIDIA drivers via nvidia-smi
print("🖥️  NVIDIA Driver Status:")
print("-" * 60)
try:
    import subprocess
    result = subprocess.run(
        ["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"],
        capture_output=True,
        text=True,
        timeout=5
    )
    if result.returncode == 0:
        lines = result.stdout.strip().split('\n')
        for i, line in enumerate(lines):
            parts = [p.strip() for p in line.split(',')]
            if len(parts) >= 3:
                print(f"   GPU {i}: {parts[0]}")
                print(f"      Driver: {parts[1]}")
                print(f"      Memory: {parts[2]}")
    else:
        print("   ⚠️  nvidia-smi command failed")
except FileNotFoundError:
    print("   ❌ nvidia-smi not found. NVIDIA drivers may not be installed.")
except Exception as e:
    print(f"   ❌ Error running nvidia-smi: {e}")

print()
print("=" * 60)

# Final verdict
print()
print("📊 Summary:")
print("-" * 60)

pytorch_ok = False
tensorflow_ok = False

try:
    import torch
    pytorch_ok = torch.cuda.is_available()
except:
    pass

try:
    import tensorflow as tf
    tensorflow_ok = len(tf.config.list_physical_devices('GPU')) > 0
except:
    pass

if pytorch_ok and tensorflow_ok:
    print("✅ Both PyTorch and TensorFlow can use GPU!")
    print("🚀 Your system is ready for GPU-accelerated AI training!")
elif pytorch_ok:
    print("✅ PyTorch can use GPU")
    print("⚠️  TensorFlow cannot use GPU")
elif tensorflow_ok:
    print("⚠️  PyTorch cannot use GPU")
    print("✅ TensorFlow can use GPU")
else:
    print("❌ Neither PyTorch nor TensorFlow can use GPU")
    print("📝 Action required:")
    print("   1. Verify NVIDIA drivers are installed (run 'nvidia-smi')")
    print("   2. Uninstall CPU-only versions: pip uninstall torch tensorflow")
    print("   3. Install GPU versions:")
    print("      - PyTorch: pip install torch --index-url https://download.pytorch.org/whl/cu121")
    print("      - TensorFlow: pip install tensorflow==2.15.0")

print()
print("=" * 60)
