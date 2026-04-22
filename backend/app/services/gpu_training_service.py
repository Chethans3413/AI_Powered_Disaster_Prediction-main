"""
GPU-Accelerated AI Training Service
Enhanced training with CUDA GPU support for faster model training
"""

import os
import json
import logging
import subprocess
try:
    import torch  # type: ignore
    import torch.nn as nn  # type: ignore
    import torch.optim as optim  # type: ignore
except Exception:  # torch is optional; fall back to CPU-only stubs
    torch = None  # type: ignore
    nn = None  # type: ignore
    optim = None  # type: ignore
from typing import Optional, Dict, Any
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class SimpleDevice:
    """Minimal stand-in for torch.device when torch is unavailable."""
    def __init__(self, device_type: str):
        self.type = device_type

    def __str__(self) -> str:  # pragma: no cover - trivial
        return self.type


class GPUTrainingService:
    """
    Enhanced training service with GPU acceleration
    """
    
    def __init__(self):
        self.device = self._setup_device()
        logger.info(f"Training device: {self.device}")

    def _setup_device(self):
        """
        Setup training device.

        Priority order:
          1. Use the device already selected by gpu_setup.configure_gpu()
             (which guarantees the NVIDIA RTX is chosen over the Intel iGPU).
          2. Fall back to torch.cuda if available.
          3. Fall back to CPU.
        """
        import os
        # Ensure PCI_BUS_ID ordering so CUDA index 0 is always the discrete GPU
        os.environ.setdefault("CUDA_DEVICE_ORDER", "PCI_BUS_ID")

        if torch is not None and hasattr(torch, "cuda") and torch.cuda.is_available():
            # Respect the device index already set by gpu_setup (default: 0 = RTX)
            cuda_index = torch.cuda.current_device()
            device = torch.device(f"cuda:{cuda_index}")  # type: ignore[attr-defined]
            try:
                logger.info(f"🚀 GPU (RTX preferred): {torch.cuda.get_device_name(cuda_index)}")
                logger.info(
                    f"💾 GPU Memory: "
                    f"{torch.cuda.get_device_properties(cuda_index).total_memory / 1e9:.2f} GB"
                )
                logger.info(f"⚡ CUDA Version: {getattr(torch.version, 'cuda', 'unknown')}")
            except Exception:
                pass
        else:
            device = SimpleDevice("cpu")
            logger.warning("⚠️ GPU not available (or torch missing), using CPU")

        return device
    
    def get_gpu_info(self) -> Dict[str, Any]:
        """
        Get detailed GPU information
        """
        using_torch = torch is not None and hasattr(torch, "cuda")
        gpu_available = using_torch and torch.cuda.is_available()  # type: ignore[truthy-bool]
        info = {
            "gpu_available": bool(gpu_available),
            "device": str(self.device),
            "using_gpu": getattr(self.device, "type", "cpu") == "cuda",
        }
        
        if gpu_available:
            try:
                info.update({
                    "gpu_name": torch.cuda.get_device_name(0),  # type: ignore[union-attr]
                    "gpu_count": torch.cuda.device_count(),  # type: ignore[union-attr]
                    "cuda_version": getattr(torch.version, "cuda", None),  # type: ignore[union-attr]
                    "cudnn_version": getattr(getattr(torch.backends, "cudnn", None), "version", lambda: None)(),  # type: ignore[union-attr]
                    "gpu_memory_total_gb": round(torch.cuda.get_device_properties(0).total_memory / 1e9, 2),  # type: ignore[union-attr]
                    "gpu_memory_allocated_gb": round(torch.cuda.memory_allocated(0) / 1e9, 2),  # type: ignore[union-attr]
                    "gpu_memory_cached_gb": round(torch.cuda.memory_reserved(0) / 1e9, 2),  # type: ignore[union-attr]
                })
            except Exception:
                pass
        else:
            # Fallback: try to detect NVIDIA GPU via nvidia-smi
            try:
                output = subprocess.check_output(
                    ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
                    stderr=subprocess.STDOUT,
                    text=True,
                    timeout=2,
                )
                lines = [l.strip() for l in output.splitlines() if l.strip()]
                if lines:
                    parts = [p.strip() for p in lines[0].split(",")]
                    info.update({
                        "nvidia_smi": True,
                        "gpu_detected": True,
                        "gpu_name": parts[0] if len(parts) > 0 else None,
                        "gpu_count": len(lines),
                        "driver_version": parts[-1] if len(parts) > 2 else None,
                    })
            except Exception:
                # nvidia-smi not available or no NVIDIA GPU
                info.setdefault("nvidia_smi", False)
        
        return info
    
    def optimize_batch_size(self, base_batch_size: int = 32) -> int:
        """
        Automatically optimize batch size based on available GPU memory
        """
        if not (torch is not None and hasattr(torch, "cuda") and torch.cuda.is_available()):
            return base_batch_size
        
        total_memory = torch.cuda.get_device_properties(0).total_memory / 1e9  # type: ignore[union-attr]
        
        # Adjust batch size based on GPU memory
        if total_memory >= 8:
            return base_batch_size * 4  # 128 for 8GB+ GPU
        elif total_memory >= 6:
            return base_batch_size * 3  # 96 for 6GB GPU
        elif total_memory >= 4:
            return base_batch_size * 2  # 64 for 4GB GPU
        else:
            return base_batch_size  # 32 for <4GB GPU
    
    def enable_mixed_precision(self) -> bool:
        """
        Check if mixed precision (FP16) training is available
        Can speed up training by 2-3x on modern GPUs
        """
        if torch is not None and hasattr(torch, "cuda") and torch.cuda.is_available():
            # Check if GPU supports mixed precision (Tensor Cores)
            compute_capability = torch.cuda.get_device_capability(0)  # type: ignore[union-attr]
            # Volta (7.0), Turing (7.5), Ampere (8.0+) support Tensor Cores
            return compute_capability[0] >= 7
        return False
    
    def clear_gpu_cache(self):
        """
        Clear GPU memory cache
        """
        if torch is not None and hasattr(torch, "cuda") and torch.cuda.is_available():
            torch.cuda.empty_cache()  # type: ignore[union-attr]
            logger.info("🧹 GPU cache cleared")
    
    def move_model_to_device(self, model: Any) -> Any:
        """
        Move model to GPU if available
        """
        # If torch is unavailable, return the model unchanged
        if torch is None:
            return model

        model = model.to(self.device)  # type: ignore[attr-defined]
        
        # Use DataParallel if multiple GPUs available
        if hasattr(torch, "cuda") and torch.cuda.device_count() > 1:  # type: ignore[union-attr]
            logger.info(f"🔗 Using {torch.cuda.device_count()} GPUs with DataParallel")
            model = nn.DataParallel(model)  # type: ignore[attr-defined]
        
        return model
    
    def get_training_config(self, model_type: str = "cnn") -> Dict[str, Any]:
        """
        Get optimized training configuration based on GPU availability
        """
        base_config = {
            "device": str(self.device),
            "using_gpu": getattr(self.device, "type", "cpu") == "cuda",
            "batch_size": 32,
            "num_workers": 4,
            "pin_memory": False,
            "mixed_precision": False,
        }
        
        if torch is not None and hasattr(torch, "cuda") and torch.cuda.is_available():
            # Optimize for GPU training
            base_config.update({
                "batch_size": self.optimize_batch_size(32),
                "num_workers": 4,  # Use multiple workers for data loading
                "pin_memory": True,  # Faster data transfer to GPU
                "mixed_precision": self.enable_mixed_precision(),
            })
            
            # Model-specific optimizations
            if model_type.lower() in ["cnn", "unet", "mask_rcnn"]:
                base_config["batch_size"] = min(base_config["batch_size"], 64)
            elif model_type.lower() in ["lstm", "rnn", "transformer"]:
                base_config["batch_size"] = min(base_config["batch_size"], 128)
        
        return base_config
    
    def benchmark_gpu(self) -> Dict[str, Any]:
        """
        Run a quick benchmark to test GPU performance
        """
        if not (torch is not None and hasattr(torch, "cuda") and torch.cuda.is_available()):
            return {"error": "GPU not available"}
        
        results = {}
        
        try:
            # Test matrix multiplication speed
            size = 2048
            iterations = 100
            
            # Warm up
            a = torch.randn(size, size, device=self.device)
            b = torch.randn(size, size, device=self.device)
            _ = torch.matmul(a, b)
            torch.cuda.synchronize()
            
            # Benchmark
            start_time = torch.cuda.Event(enable_timing=True)
            end_time = torch.cuda.Event(enable_timing=True)
            
            start_time.record()
            for _ in range(iterations):
                c = torch.matmul(a, b)
            end_time.record()
            
            torch.cuda.synchronize()
            elapsed_time = start_time.elapsed_time(end_time) / 1000  # Convert to seconds
            
            tflops = (2 * size**3 * iterations) / (elapsed_time * 1e12)
            
            results = {
                "benchmark_completed": True,
                "matrix_size": f"{size}x{size}",
                "iterations": iterations,
                "elapsed_time_seconds": round(elapsed_time, 3),
                "performance_tflops": round(tflops, 2),
                "operations_per_second": round(iterations / elapsed_time, 2),
            }
            
            logger.info(f"🚀 GPU Benchmark: {tflops:.2f} TFLOPS")
            
        except Exception as e:
            logger.error(f"Benchmark failed: {e}")
            results = {"error": str(e)}
        
        return results


# Global instance
gpu_service = GPUTrainingService()


def get_gpu_info() -> Dict[str, Any]:
    """Get GPU information"""
    return gpu_service.get_gpu_info()


def is_gpu_available() -> bool:
    """Check if GPU is available"""
    return bool(torch is not None and hasattr(torch, "cuda") and torch.cuda.is_available())


def get_device() -> str:
    """Get current training device"""
    return str(gpu_service.device)
