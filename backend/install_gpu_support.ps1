# ============================================================
# Install GPU-Enabled Deep Learning Frameworks
# For NVIDIA GPUs on Windows
# ============================================================

Write-Host "🚀 Installing GPU-enabled TensorFlow and PyTorch..." -ForegroundColor Green
Write-Host ""

# Step 1: Check if we're in the virtual environment
Write-Host "📋 Step 1: Checking virtual environment..." -ForegroundColor Cyan
if (-not $env:VIRTUAL_ENV) {
    Write-Host "⚠️  WARNING: You're not in a virtual environment!" -ForegroundColor Yellow
    Write-Host "   Please activate your virtual environment first:" -ForegroundColor Yellow
    Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor White
    Write-Host ""
    $continue = Read-Host "Continue anyway? (y/N)"
    if ($continue -ne "y") {
        exit
    }
}

Write-Host "✅ Virtual environment detected" -ForegroundColor Green
Write-Host ""

# Step 2: Uninstall CPU-only versions
Write-Host "🗑️  Step 2: Uninstalling CPU-only versions..." -ForegroundColor Cyan
pip uninstall -y torch torchvision torchaudio tensorflow tensorflow-cpu tensorflow-intel
Write-Host "✅ Cleanup complete" -ForegroundColor Green
Write-Host ""

# Step 3: Install GPU-enabled PyTorch (CUDA 12.1)
Write-Host "🔥 Step 3: Installing GPU-enabled PyTorch (CUDA 12.1)..." -ForegroundColor Cyan
Write-Host "   This may take a few minutes..." -ForegroundColor Yellow
pip install torch==2.1.2 torchvision==0.16.2 torchaudio==2.1.2 --index-url https://download.pytorch.org/whl/cu121
Write-Host "✅ PyTorch GPU installation complete" -ForegroundColor Green
Write-Host ""

# Step 4: Install GPU-enabled TensorFlow
Write-Host "🔥 Step 4: Installing GPU-enabled TensorFlow..." -ForegroundColor Cyan
Write-Host "   This may take a few minutes..." -ForegroundColor Yellow
pip install tensorflow==2.15.0
Write-Host "✅ TensorFlow GPU installation complete" -ForegroundColor Green
Write-Host ""

# Step 5: Verify installations
Write-Host "🔍 Step 5: Verifying GPU support..." -ForegroundColor Cyan
Write-Host ""

# Test PyTorch
Write-Host "Testing PyTorch CUDA availability:" -ForegroundColor White
python -c "import torch; print(f'  PyTorch Version: {torch.__version__}'); print(f'  CUDA Available: {torch.cuda.is_available()}'); print(f'  GPU Name: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"N/A\"}')"
Write-Host ""

# Test TensorFlow
Write-Host "Testing TensorFlow GPU support:" -ForegroundColor White
python -c "import tensorflow as tf; print(f'  TensorFlow Version: {tf.__version__}'); gpus = tf.config.list_physical_devices('GPU'); print(f'  GPU Devices: {len(gpus)}'); [print(f'    - {gpu.name}') for gpu in gpus]"
Write-Host ""

Write-Host "============================================================" -ForegroundColor Green
Write-Host "✅ Installation Complete!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Restart your backend server" -ForegroundColor White
Write-Host "2. Check the GPU status in your admin panel" -ForegroundColor White
Write-Host "3. Start training AI models - they will now use your NVIDIA GPU!" -ForegroundColor White
Write-Host ""
Write-Host "If you see 'CUDA Available: True' above, your GPU is ready! 🎉" -ForegroundColor Yellow
