"""Stanza model va checkpoint metama'lumotlarini CPUda tekshirish."""

import argparse
import hashlib
import json
from pathlib import Path

import torch


def describe(path, checkpoint):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    data = torch.load(path, map_location="cpu", weights_only=True)
    config = data["config"]
    history = data["dev_score_history"]
    if not history or config.get("ufeats_embedding_fixed") is not True:
        raise ValueError(f"FEATS bayrog'i yoki dev tarixi yo'q: {path}")
    if config.get("use_ufeats") is not True:
        raise ValueError(f"FEATS o'chirilgan: {path}")
    if checkpoint and not data.get("optimizer_state_dict"):
        raise ValueError(f"Checkpoint optimizer holatini saqlamagan: {path}")
    return {
        "sha256": digest,
        "global_step": data["global_step"],
        "last_best_step": data["last_best_step"],
        "best_dev_las": max(history),
        "ufeats_embedding_fixed": config["ufeats_embedding_fixed"],
        "use_ufeats": config["use_ufeats"],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--checkpoint", type=Path)
    args = parser.parse_args()
    model = describe(args.model, False)
    result = {"model": model}
    if args.checkpoint is not None:
        checkpoint = describe(args.checkpoint, True)
        if (model["global_step"] > checkpoint["global_step"]
                or model["best_dev_las"] != checkpoint["best_dev_las"]):
            raise ValueError("Eng yaxshi model va checkpoint mos emas.")
        result["checkpoint"] = checkpoint
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
