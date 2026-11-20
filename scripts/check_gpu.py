"""Report installed PyTorch CUDA capability without installing anything."""
import json
import sys
import time


def main():
    try:
        import torch
    except ImportError:
        print("PyTorch o'rnatilmagan. Uni rasmiy PyTorch selector'dan tanlang "
              "va loyiha o'rnatishidan alohida o'rnating: "
              "https://pytorch.org/get-started/locally/")
        return 0

    report = {
        "python": sys.version.split()[0],
        "torch": torch.__version__,
        "cuda_build": torch.version.cuda,
        "cuda_available": torch.cuda.is_available(),
        "cuda_arch_list": torch.cuda.get_arch_list(),
    }
    if not torch.cuda.is_available():
        report["message"] = "PyTorch CUDA qurilmasini topmadi; CPU rejimi mavjud."
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0

    properties = torch.cuda.get_device_properties(0)
    capability = torch.cuda.get_device_capability(0)
    arch_tag = f"sm_{capability[0]}{capability[1]}"
    report.update({
        "device_index": 0,
        "device_name": properties.name,
        "vram_total_gib": round(properties.total_memory / (1024 ** 3), 3),
        "compute_capability": list(capability),
        "device_arch_in_build": arch_tag in report["cuda_arch_list"],
    })
    torch.manual_seed(42)
    left = torch.randn(256, 256, device="cuda")
    right = torch.randn(256, 256, device="cuda")
    _ = left @ right
    torch.cuda.synchronize()
    started = time.perf_counter()
    product = left @ right
    torch.cuda.synchronize()
    elapsed_ms = (time.perf_counter() - started) * 1000
    report["matrix_multiplication"] = {
        "shape": list(product.shape),
        "finite": bool(torch.isfinite(product).all().item()),
        "max_abs": float(product.abs().max().item()),
        "elapsed_ms": round(elapsed_ms, 3),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
