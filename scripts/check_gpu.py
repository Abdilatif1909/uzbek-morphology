"""Report installed PyTorch CUDA capability without installing anything."""
import json
import sys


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
    }
    if not torch.cuda.is_available():
        report["message"] = "PyTorch CUDA qurilmasini topmadi; CPU rejimi mavjud."
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0

    properties = torch.cuda.get_device_properties(0)
    report.update({
        "device_index": 0,
        "device_name": properties.name,
        "vram_total_gib": round(properties.total_memory / (1024 ** 3), 3),
        "compute_capability": f"{properties.major}.{properties.minor}",
    })
    torch.manual_seed(42)
    left = torch.randn(1024, 1024, device="cuda")
    right = torch.randn(1024, 1024, device="cuda")
    product = left @ right
    torch.cuda.synchronize()
    report["matrix_multiplication"] = {
        "shape": list(product.shape),
        "finite": bool(torch.isfinite(product).all().item()),
        "max_abs": float(product.abs().max().item()),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
