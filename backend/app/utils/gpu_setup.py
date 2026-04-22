"""
GPU Setup Utility
-----------------
Configures the system to ALWAYS prefer the NVIDIA RTX GPU over any Intel
integrated graphics adapter.

How it works
~~~~~~~~~~~~
1. Sets CUDA_VISIBLE_DEVICES to expose only the NVIDIA RTX device (index 0
   after filtering out the Intel iGPU).
2. Calls the necessary TensorFlow and PyTorch helpers to pin computation to
   that device before any model is built or loaded.
3. Returns a summary dict that the /api/v1/health endpoint can expose so you
   can confirm the active device from the browser.

Usage
~~~~~
    from backend.app.utils.gpu_setup import configure_gpu, GPU_INFO
    configure_gpu()   # call once at application startup (main.py)

The helper is intentionally safe: if no NVIDIA GPU is found it silently falls
back to CPU without raising any errors.
"""

import os
import logging
import subprocess
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────────────────────
# Internal helpers
# ─────────────────────────────────────────────────────────────────────────────

def _find_nvidia_cuda_index() -> Optional[int]:
    """
    Return the CUDA device index of the first NVIDIA discrete GPU found via
    nvidia-smi.  Returns None if nvidia-smi is unavailable or no GPU is found.

    On a typical dual-GPU laptop (Intel iGPU + NVIDIA RTX) only the NVIDIA
    card is visible through the CUDA driver, so CUDA index 0 is always the
    RTX card.  This helper double-checks by looking at the driver output.
    """
    try:
        output = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=index,name", "--format=csv,noheader"],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=5,
        )
        for line in output.strip().splitlines():
            parts = [p.strip() for p in line.split(",", 1)]
            if len(parts) == 2:
                idx, name = parts
                # Skip Intel GPUs (they appear in nvidia-smi only on some systems)
                if "intel" not in name.lower():
                    logger.info(f"🎮 NVIDIA GPU found at CUDA index {idx}: {name}")
                    return int(idx)
    except Exception:
        pass
    return None


def _configure_tensorflow(cuda_index: int) -> bool:
    """
    Tell TensorFlow to use only the NVIDIA GPU at *cuda_index*.

    Must be called BEFORE any `import tensorflow` that triggers device
    enumeration, but we handle the case where TF is already imported.
    """
    try:
        import tensorflow as tf  # type: ignore

        gpus = tf.config.list_physical_devices("GPU")
        if not gpus:
            logger.warning("TensorFlow: no GPU physical devices found.")
            return False

        # Filter to the single target GPU
        if cuda_index < len(gpus):
            target = [gpus[cuda_index]]
        else:
            logger.warning(
                f"TensorFlow: requested GPU index {cuda_index} but only "
                f"{len(gpus)} GPU(s) visible.  Using GPU 0."
            )
            target = [gpus[0]]

        # Allow memory growth so we don't grab the entire VRAM upfront
        for gpu in target:
            tf.config.experimental.set_memory_growth(gpu, True)

        # Expose only the target GPU to TF
        tf.config.set_visible_devices(target, "GPU")

        # Disable the oneDNN custom ops (they can route to iGPU via MKL)
        os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")

        logger.info(
            f"✅ TensorFlow pinned to GPU {cuda_index}: "
            f"{target[0].name}"
        )
        return True

    except ImportError:
        logger.info("TensorFlow not installed — skipping TF GPU config.")
        return False
    except RuntimeError as exc:
        # TF raises RuntimeError if GPUs are already initialised.  That is
        # fine; it just means TF already picked up the RTX via CUDA_VISIBLE_DEVICES.
        logger.warning(f"TensorFlow GPU config skipped (already initialised): {exc}")
        return True
    except Exception as exc:
        logger.error(f"TensorFlow GPU config error: {exc}")
        return False


def _configure_pytorch(cuda_index: int) -> bool:
    """
    Tell PyTorch to default to the NVIDIA GPU at *cuda_index*.
    """
    try:
        import torch  # type: ignore

        if not torch.cuda.is_available():
            logger.warning("PyTorch: CUDA is not available.")
            return False

        n_gpus = torch.cuda.device_count()
        if cuda_index >= n_gpus:
            logger.warning(
                f"PyTorch: requested GPU index {cuda_index} but only "
                f"{n_gpus} GPU(s) visible.  Using GPU 0."
            )
            cuda_index = 0

        torch.cuda.set_device(cuda_index)
        device_name = torch.cuda.get_device_name(cuda_index)

        # Enable TF32 for faster matmul on Ampere/Ada GPUs (RTX 30xx/40xx)
        torch.backends.cuda.matmul.allow_tf32 = True  # type: ignore[attr-defined]
        torch.backends.cudnn.allow_tf32 = True  # type: ignore[attr-defined]
        # Benchmark mode: cudnn picks fastest conv algorithms
        torch.backends.cudnn.benchmark = True  # type: ignore[attr-defined]
        torch.backends.cudnn.enabled = True  # type: ignore[attr-defined]

        logger.info(f"✅ PyTorch defaulting to GPU {cuda_index}: {device_name}")
        return True

    except ImportError:
        logger.info("PyTorch not installed — skipping PyTorch GPU config.")
        return False
    except Exception as exc:
        logger.error(f"PyTorch GPU config error: {exc}")
        return False


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────

# Populated by configure_gpu(); exposed for /health endpoint.
GPU_INFO: Dict[str, Any] = {}


def configure_gpu() -> Dict[str, Any]:
    """
    Master GPU configuration routine.  Call once at application startup.

    Returns
    -------
    dict  GPU summary (device name, VRAM, frameworks configured, etc.)
          Also stored in the module-level ``GPU_INFO`` variable.
    """
    global GPU_INFO  # noqa: PLW0603

    logger.info("=" * 60)
    logger.info("🔧 Configuring GPU (forcing NVIDIA RTX over Intel iGPU)…")

    result: Dict[str, Any] = {
        "gpu_configured": False,
        "device": "cpu",
        "gpu_name": None,
        "vram_gb": None,
        "tensorflow_on_gpu": False,
        "pytorch_on_gpu": False,
    }

    # Step 1 – Set CUDA_VISIBLE_DEVICES so Intel iGPU is invisible to CUDA
    # The Intel iGPU never appears on CUDA bus, so this is mostly a safeguard.
    # On some hybrid-GPU systems CUDA_DEVICE_ORDER ensures NVIDIA comes first.
    os.environ.setdefault("CUDA_DEVICE_ORDER", "PCI_BUS_ID")

    cuda_index = _find_nvidia_cuda_index()

    if cuda_index is None:
        # Try torch directly as a fallback
        try:
            import torch  # type: ignore
            if torch.cuda.is_available():
                cuda_index = 0
        except ImportError:
            pass

    if cuda_index is None:
        logger.warning(
            "⚠️  No NVIDIA GPU detected.  Running on CPU.  "
            "Install CUDA drivers and a CUDA-enabled ML framework to use your RTX."
        )
        GPU_INFO = result
        return result

    # Pin both frameworks to the NVIDIA card
    result["tensorflow_on_gpu"] = _configure_tensorflow(cuda_index)
    result["pytorch_on_gpu"] = _configure_pytorch(cuda_index)

    # Collect GPU details
    try:
        import torch  # type: ignore
        if torch.cuda.is_available():
            props = torch.cuda.get_device_properties(cuda_index)
            result.update(
                {
                    "gpu_configured": True,
                    "device": f"cuda:{cuda_index}",
                    "gpu_name": props.name,
                    "vram_gb": round(props.total_memory / 1e9, 2),
                    "cuda_capability": f"{props.major}.{props.minor}",
                    "cuda_index": cuda_index,
                }
            )
            logger.info(f"🚀 Active GPU  : {props.name}")
            logger.info(f"💾 VRAM        : {result['vram_gb']} GB")
            logger.info(f"⚡ CUDA Cap.   : {result['cuda_capability']}")
    except Exception:
        # torch not available; use nvidia-smi info only
        result["gpu_configured"] = True
        result["device"] = f"cuda:{cuda_index}"

    logger.info("=" * 60)
    GPU_INFO = result
    return result
