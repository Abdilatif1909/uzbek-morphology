import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STANZA_PYTHON = ROOT / "venv-stanza" / "Scripts" / "python.exe"


def test_stanza_features_change_scores():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    subprocess.run(
        [str(STANZA_PYTHON), "-B", str(Path(__file__).resolve()), "--probe"],
        cwd=ROOT, env=env, check=True,
    )


def test_stanza_checkpoint_restores_training_state(tmp_path):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    subprocess.run(
        [str(STANZA_PYTHON), "-B", str(Path(__file__).resolve()),
         "--checkpoint-probe", str(tmp_path)],
        cwd=ROOT, env=env, check=True,
    )
    subprocess.run(
        [str(STANZA_PYTHON), "-B", str(ROOT / "scripts" / "stanza_checkpoint_info.py"),
         "--model", str(tmp_path / "model.pt"),
         "--checkpoint", str(tmp_path / "model_checkpoint.pt")],
        cwd=ROOT, env=env, check=True,
    )


def probe(checkpoint_dir=None):
    import random
    import torch
    from stanza.models.parser import parse_args
    from stanza.models.depparse.data import DataLoader
    from stanza.models.depparse.trainer import GraphTrainer, Trainer, unpack_batch
    from stanza.utils.conll import CoNLL

    random.seed(42)
    torch.manual_seed(42)
    torch.set_num_threads(1)
    args = parse_args([
        "--lang", "uz", "--shorthand", "uz_synthetic",
        "--no_pretrain", "--no_bert_model", "--no_char", "--no_xpos",
        "--word_cutoff", "0", "--hidden_dim", "8",
        "--deep_biaff_hidden_dim", "8", "--deep_biaff_output_dim", "8",
        "--tag_emb_dim", "8", "--word_emb_dim", "8", "--num_layers", "1",
        "--no_linearization", "--no_distance",
    ])

    def sentence(pos1, pos2, feats1, feats2):
        return (
            f"1\tbola\t_\t{pos1}\t_\t{feats1}\t2\tnsubj\t_\t_\n"
            f"2\tyugurdi\t_\t{pos2}\t_\t{feats2}\t0\troot\t_\t_\n\n"
        )

    base = sentence("NOUN", "VERB", "Case=Nom|Number=Sing", "Tense=Past|VerbForm=Fin")
    feats = sentence("NOUN", "VERB", "Case=Acc|Number=Plur", "Tense=Pres|VerbForm=Inf")
    upos = sentence("ADJ", "AUX", "Case=Nom|Number=Sing", "Tense=Past|VerbForm=Fin")
    vocab_doc = CoNLL.conll2doc(input_str=base + sentence(
        "ADJ", "AUX", "Case=Acc|Number=Plur", "Tense=Pres|VerbForm=Inf"))
    vocab = DataLoader(vocab_doc, 100, args, None, evaluation=False).vocab
    trainer = GraphTrainer(args=args, vocab=vocab, device=torch.device("cpu"),
                           build_optimizer=checkpoint_dir is not None)
    assert trainer.args["ufeats_embedding_fixed"] is True
    assert trainer.args["use_ufeats"] is True
    model = trainer.model.eval()
    with torch.no_grad():
        torch.nn.init.normal_(model.unlabeled.scorer.W_bilin.weight, std=0.1)
        torch.nn.init.normal_(model.deprel.scorer.W_bilin.weight, std=0.1)

    def batch(text):
        return DataLoader(CoNLL.conll2doc(input_str=text), 100, args, None,
                          vocab=vocab, evaluation=True)[0]

    base_batch, feats_batch, upos_batch = map(batch, (base, feats, upos))
    assert torch.equal(base_batch[0], feats_batch[0])
    assert torch.equal(base_batch[4], feats_batch[4])
    assert not torch.equal(base_batch[6], feats_batch[6])
    assert torch.equal(base_batch[6], upos_batch[6])
    assert not torch.equal(base_batch[4], upos_batch[4])

    def scores(value):
        inputs, _, word_idx, lengths, word_lengths, text = unpack_batch(
            value, torch.device("cpu"))
        return model.forward_scores(*inputs, word_idx, lengths, word_lengths, text)[:2]

    with torch.no_grad():
        baseline, changed_feats, changed_upos = map(
            scores, (base_batch, feats_batch, upos_batch))
        for name, original, new_feats, new_upos in zip(
                ("arc", "deprel"), baseline, changed_feats, changed_upos):
            assert not torch.equal(original, new_feats), name
            assert not torch.equal(original, new_upos), name
            print(f"{name}: feats_equal=False upos_equal=False")
        model.args["ufeats_embedding_fixed"] = False
        old_base, old_feats = map(scores, (base_batch, feats_batch))
        assert all(torch.equal(a, b) for a, b in zip(old_base, old_feats))
        print("legacy_feats_equal=True")
    if checkpoint_dir is not None:
        model.args["ufeats_embedding_fixed"] = True
        trainer.global_step = 100
        trainer.last_best_step = 100
        trainer.dev_score_history = [0.2]
        checkpoint_dir = Path(checkpoint_dir)
        trainer.save(str(checkpoint_dir / "model.pt"))
        trainer.save(str(checkpoint_dir / "model_checkpoint.pt"), save_optimizer=True)
        restored = Trainer.load(str(checkpoint_dir / "model_checkpoint.pt"),
                                pretrain=None, device=torch.device("cpu"))
        assert restored.global_step == 100
        assert restored.last_best_step == 100
        assert restored.dev_score_history == [0.2]
        assert restored.args["ufeats_embedding_fixed"] is True
        assert restored.optimizer
        print("checkpoint_state_restored=True")


if __name__ == "__main__" and sys.argv[1:] == ["--probe"]:
    probe()
elif __name__ == "__main__" and sys.argv[1:2] == ["--checkpoint-probe"]:
    probe(sys.argv[2])
