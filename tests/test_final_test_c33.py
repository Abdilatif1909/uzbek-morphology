import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

import final_test_c33 as ft
import tier23_cv_significance as c31
from evaluation import SentenceCounts

CONLLU = (
    "# sent_id = a1\n# text = Oʻg'il Keldi .\n"
    "1\tOʻg'il\to'g'il\tNOUN\t_\tCase=Nom\t2\tnsubj\t_\t_\n"
    "2\tKeldi\tkel\tVERB\t_\tTense=Past\t0\troot\t_\t_\n"
    "3\t.\t.\tPUNCT\t_\t_\t2\tpunct\t_\t_\n\n"
)


class TestFileGuardTest(unittest.TestCase):
    """Bayroqsiz (quruq sinov) rejimda test fayllariga murojaat xato beradi."""

    def test_test_file_refused_before_any_read(self):
        manifest = {"files": {name: {"sha256": "x"} for name in ft.TEST_FILES}}
        with mock.patch.object(ft, "sha256", side_effect=AssertionError("fayl o'qildi")):
            for name in sorted(ft.TEST_FILES):
                with self.assertRaises(ft.TestAccessError):
                    ft.checked_split_file(ROOT / "data" / "splits" / "v4", manifest, name, final_test=False)

    def test_dry_run_sources_are_fold_validation_only(self):
        self.assertFalse(set(ft.DRY_RUN_SOURCES.values()) & ft.TEST_FILES)
        self.assertEqual(set(ft.FINAL_SOURCES.values()), set(ft.TEST_FILES))
        with tempfile.TemporaryDirectory() as tmp:
            manifest = {"files": {}}
            for name in ft.DRY_RUN_SOURCES.values():
                (Path(tmp) / name).write_text(CONLLU, encoding="utf-8")
                manifest["files"][name] = {"sha256": ft.sha256(Path(tmp) / name)}
            for dataset in ft.DRY_RUN_SOURCES:
                path = ft.source_file(tmp, manifest, dataset, final_test=False)
                self.assertEqual(path.name, ft.DRY_RUN_SOURCES[dataset])

    def test_inner_dev_source_checks_final_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "final_dev.conllu").write_text(CONLLU, encoding="utf-8")
            dev = {"filename": "final_dev.conllu", "sha256": ft.sha256(tmp / "final_dev.conllu")}
            (tmp / "manifest.json").write_text(ft.json.dumps({"dev": dev}), encoding="utf-8")
            good = ft.sha256(tmp / "manifest.json")
            self.assertEqual(ft.inner_dev_file(tmp, good).name, "final_dev.conllu")
            with self.assertRaises(ValueError):
                ft.inner_dev_file(tmp, "0" * 64)
            (tmp / "final_dev.conllu").write_text(CONLLU + CONLLU, encoding="utf-8")
            with self.assertRaises(ValueError):
                ft.inner_dev_file(tmp, good)
        self.assertEqual(ft.parse_args(["--dry-run-source", "inner_dev"]).dry_run_source, "inner_dev")
        self.assertEqual(ft.parse_args([]).dry_run_source, "folds")
        with mock.patch("sys.stderr"), self.assertRaises(SystemExit):
            ft.parse_args(["--final-test", "--confirm", ft.CONFIRM_TOKEN, "--dry-run-source", "inner_dev"])

    def test_final_test_file_still_needs_manifest_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "uzudt_test.conllu").write_text(CONLLU, encoding="utf-8")
            manifest = {"files": {"uzudt_test.conllu": {"sha256": "0" * 64}}}
            with self.assertRaises(ValueError):
                ft.checked_split_file(tmp, manifest, "uzudt_test.conllu", final_test=True)

    def test_open_guard(self):
        for name in sorted(ft.TEST_FILES):
            with self.assertRaises(ft.TestAccessError):
                ft.open_guard("open", (str(ROOT / "data" / "splits" / "v4" / name), "r", 0))
            with self.assertRaises(ft.TestAccessError):
                ft.open_guard("open", (Path("X") / name.upper(), "r", 0))
        ft.open_guard("open", ("fold1_valid.conllu", "r", 0))
        ft.open_guard("os.listdir", ("uzudt_test.conllu",))

    def test_audit_hook_blocks_open_in_process(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "ut_test.conllu"
            target.write_text("secret", encoding="utf-8")
            code = (
                "import sys; sys.path[:0] = [sys.argv[2], sys.argv[3]]\n"
                "import final_test_c33 as ft\n"
                "sys.addaudithook(ft.open_guard)\n"
                "try:\n    open(sys.argv[1]).read()\nexcept ft.TestAccessError:\n    print('BLOCKED')\n"
            )
            completed = subprocess.run(
                [sys.executable, "-c", code, str(target), str(ROOT / "scripts"), str(ROOT / "src")],
                capture_output=True, text=True, check=False, cwd=ROOT)
            self.assertEqual(completed.stdout.strip(), "BLOCKED", completed.stderr)


class ArgsTest(unittest.TestCase):
    def test_default_is_dry_run(self):
        self.assertFalse(ft.parse_args([]).final_test)

    def test_final_requires_exact_confirmation(self):
        with mock.patch("sys.stderr"):
            for argv in (["--final-test"], ["--final-test", "--confirm", "yes"],
                         ["--confirm", ft.CONFIRM_TOKEN]):
                with self.assertRaises(SystemExit):
                    ft.parse_args(argv)
        self.assertTrue(ft.parse_args(["--final-test", "--confirm", ft.CONFIRM_TOKEN]).final_test)


class Tier1AndViewsTest(unittest.TestCase):
    def test_dry_run_tier1_does_not_touch_final_tests(self):
        class NoFinal(dict):
            def __getitem__(self, key):
                if key == "final_tests":
                    raise AssertionError("final_tests o'qildi")
                return super().__getitem__(key)

        row = {"sent_id": "a", "tokens": 1, "uas_correct": 1, "las_correct": 1,
               "nonpunct_tokens": 1, "nonpunct_uas_correct": 1, "nonpunct_las_correct": 1}
        runs = [{"fold": f, "evaluation": {"sentence_scores": [dict(row, sent_id=f"f{f}")]}}
                for f in range(1, 6)]
        report = NoFinal(cv_validation={"fold_runs": runs}, final_tests={})
        out = ft.tier1_scores(report, final_test=False)
        self.assertEqual(sorted(out["by_id"]), [f"f{f}" for f in range(1, 6)])
        orders = {"uzudt_197": [("f3", 1), ("f1", 1)], "uzudt_195": [("f1", 1)], "ut_500": [("f2", 1)]}
        views = ft.tier1_views({"form_only": out}, orders, {"f1"}, final_test=False)["form_only"]
        self.assertEqual([r.sent_id for r in views["uzudt_197"]], ["f3", "f1"])
        self.assertEqual([r.sent_id for r in views["ut_500"]], ["f2"])

    def test_flagged_ids(self):
        ids = ["s1", "s110", "s2", "s131"]
        self.assertEqual(ft.flagged_ids(ids, final_test=True), {"s110", "s131"})
        self.assertEqual(ft.flagged_ids(ids, final_test=False), {"s1", "s110"})


class InputMergeTest(unittest.TestCase):
    def test_cased_and_lower_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            gold = tmp / "gold.conllu"
            gold.write_text(CONLLU, encoding="utf-8")
            for register in ("lower", "cased"):
                path = ft.prepare_input(gold, tmp / register / "in.conllu", "gold_upos", register)
                text = path.read_text(encoding="utf-8")
                self.assertNotIn("Case=Nom", text)
                self.assertIn("NOUN", text)
                forms = [line.split("\t")[1] for line in text.splitlines() if line[:1].isdigit()]
                self.assertEqual(forms[1], "keldi" if register == "lower" else "Keldi")
                native = tmp / register / "native.conllu"
                lines = []
                for line in text.splitlines():
                    cols = line.split("\t")
                    if len(cols) == 10:
                        cols[6], cols[7] = ("0", "root") if cols[0] == "2" else ("2", "dep")
                    lines.append("\t".join(cols))
                native.write_text("\n".join(lines) + "\n", encoding="utf-8")
                merged = ft.merge(gold, native, tmp / register / "merged.conllu", register)
                out = merged.read_text(encoding="utf-8")
                self.assertIn("1\tOʻg'il\to'g'il\tNOUN", out)
                self.assertIn("\t2\tdep\t", out)
            with self.assertRaises(ValueError):
                ft.merge(gold, tmp / "lower" / "native.conllu", tmp / "bad.conllu", "cased")


def rows(ids, rng, factor=1):
    out = []
    for sent_id in ids:
        tokens = 4
        las = rng.randint(0, tokens)
        out.append(SentenceCounts(sent_id=sent_id, tokens=tokens * factor,
                                  uas_correct=(las + rng.randint(0, tokens - las)) * factor,
                                  las_correct=las * factor, nonpunct_tokens=3 * factor,
                                  nonpunct_uas_correct=min(3, las) * factor,
                                  nonpunct_las_correct=min(3, las) * factor))
    return out


class StatisticsTest(unittest.TestCase):
    def test_holm_family_and_descriptive_blocks(self):
        rng = random.Random(0)
        seeds = list(ft.train_c33.STANZA_SEEDS)
        ids = [f"s{i}" for i in range(8)]
        orders = {view: [(i, 4) for i in (ids[2:] if view == "uzudt_195" else ids)] for view in ft.VIEWS}
        evaluations = {}
        for view in ft.VIEWS:
            view_ids = [i for i, _ in orders[view]]
            by_fit = {}
            for c in ft.MAIN_CONDITIONS:
                for s in seeds:
                    by_fit[f"stanza-{c}-cfg03-seed{s}"] = {"rows": rows(view_ids, rng)}
            for c in ft.UDPIPE_CONDITIONS:
                by_fit[f"udpipe-{c}-cfg{ft.train_c33.UDPIPE_CFG[c]:02d}"] = {"rows": rows(view_ids, rng)}
            evaluations[view] = by_fit
        tier1 = {c: {v: rows([i for i, _ in orders[v]], rng) for v in ft.TIER1_VIEWS}
                 for c in ft.MAIN_CONDITIONS}
        with mock.patch.object(c31, "RESAMPLES", 50), mock.patch.object(ft, "RESAMPLES", 50):
            stats = ft.statistics_for(evaluations, orders, tier1, seeds)
        self.assertEqual(set(stats["holm"]), set(ft.HOLM_VIEWS))
        for view in ft.HOLM_VIEWS:
            self.assertEqual(len(stats["holm"][view]), 12)
            self.assertTrue(all("p_holm" in r for r in stats["holm"][view]))
        for block in ("sensitivity", "predicted_morphology", "tier1"):
            for rows_ in stats[block].values():
                self.assertTrue(all("p_value" not in r and "p_holm" not in r for r in rows_))
        interaction = [r for r in stats["sensitivity"]["uzudt_195"] if r["comparison"] == "rq2_interaction"]
        self.assertTrue(interaction and all("a" not in r for r in interaction))
        self.assertEqual(len(stats["ut_register"]), (3 + 4) * 2)
        self.assertEqual(stats["order_checks"]["uzudt_195"]["sentences"], 6)

    def test_order_mismatch_rejected(self):
        rng = random.Random(1)
        with self.assertRaises(ValueError):
            ft.check_rows(rows(["b", "a"], rng), [("a", 4), ("b", 4)], 1, "x")


if __name__ == "__main__":
    unittest.main()
