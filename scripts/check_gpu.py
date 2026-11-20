"""Report installed PyTorch CUDA capability without installing anything."""
import argparse
import json
import sys
import time


def _benchmark_matmul(torch, left, right, autocast_bf16):
    def multiply():
        if autocast_bf16:
            with torch.autocast(device_type="cuda", dtype=torch.bfloat16):
                return left @ right
        return left @ right

    torch.cuda.empty_cache()
    warmup = multiply()
    torch.cuda.synchronize()
    del warmup
    torch.cuda.synchronize()
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()

    started = time.perf_counter()
    product = multiply()
    torch.cuda.synchronize()
    elapsed_ms = (time.perf_counter() - started) * 1000
    result = {
        "shape": list(product.shape),
        "dtype": str(product.dtype),
        "finite": bool(torch.isfinite(product).all().item()),
        "elapsed_ms": round(elapsed_ms, 3),
        "peak_allocated_mib": round(
            torch.cuda.max_memory_allocated() / (1024 ** 2), 2),
        "peak_reserved_mib": round(
            torch.cuda.max_memory_reserved() / (1024 ** 2), 2),
    }
    del product
    return result


def _run_extended(torch):
    torch.manual_seed(42)
    left = torch.randn((4096, 4096), device="cuda", dtype=torch.float32)
    right = torch.randn((4096, 4096), device="cuda", dtype=torch.float32)

    allow_tf32 = torch.backends.cuda.matmul.allow_tf32
    torch.backends.cuda.matmul.allow_tf32 = False
    try:
        fp32_result = _benchmark_matmul(torch, left, right, autocast_bf16=False)
        bf16_result = _benchmark_matmul(torch, left, right, autocast_bf16=True)
    finally:
        torch.backends.cuda.matmul.allow_tf32 = allow_tf32
    del left, right
    torch.cuda.empty_cache()

    inputs = torch.randn((256, 32), device="cuda")
    teacher = torch.randn((32, 4), device="cuda")
    labels = (inputs @ teacher).argmax(dim=1)
    model = torch.nn.Sequential(
        torch.nn.Linear(32, 64),
        torch.nn.ReLU(),
        torch.nn.Linear(64, 4),
    ).cuda()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    criterion = torch.nn.CrossEntropyLoss()

    initial_loss = float(criterion(model(inputs), labels).item())
    torch.cuda.reset_peak_memory_stats()
    started = time.perf_counter()
    for _ in range(100):
        optimizer.zero_grad(set_to_none=True)
        loss = criterion(model(inputs), labels)
        loss.backward()
        optimizer.step()
    torch.cuda.synchronize()
    elapsed_ms = (time.perf_counter() - started) * 1000
    final_loss = float(criterion(model(inputs), labels).item())
    if not final_loss < initial_loss:
        raise RuntimeError(
            f"MLP loss kamaymadi: boshlang'ich={initial_loss}, yakuniy={final_loss}")

    return {
        "matmul_4096": {
            "fp32": fp32_result,
            "bf16_autocast": bf16_result,
        },
        "mlp_autograd": {
            "steps": 100,
            "initial_loss": initial_loss,
            "final_loss": final_loss,
            "loss_decreased": True,
            "elapsed_ms": round(elapsed_ms, 3),
            "peak_allocated_mib": round(
                torch.cuda.max_memory_allocated() / (1024 ** 2), 2),
            "peak_reserved_mib": round(
                torch.cuda.max_memory_reserved() / (1024 ** 2), 2),
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--extended", action="store_true",
        help="4096x4096 matmul va MLP autograd yuklama sinovlarini bajaring",
    )
    args = parser.parse_args()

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
    if args.extended:
        report["extended"] = _run_extended(torch)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
