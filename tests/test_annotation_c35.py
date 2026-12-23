import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import annotation_c35 as c35

CONLLU = """# sent_id = a
1\tuyning\tuy\tNOUN\t_\tCase=Gen|Number=Sing|Poss=Yes\t2\tnmod:poss\t_\t_
2\ttomi\ttom\tNOUN\t_\tCase=Nom|Number=Sing|Number[psor]=Sing|Person[psor]=3\t3\tnsubj\t_\t_
3\tbor\tbor\tADJ\t_\t_\t0\troot\t_\t_
4\tmening\tmen\tPRON\t_\tCase=Gen|Number=Sing|Person=1|PronType=Prs\t3\tnmod\t_\t_

# sent_id = b
1\tkitob\tkitob\tNOUN\t_\tPoss=Yes\t0\troot\t_\t_

"""


def test_count_and_signatures(tmp_path):
    path = tmp_path / "x.conllu"
    path.write_text(CONLLU, encoding="utf-8")
    sentences = c35.read_conllu(path)
    r = c35.count(sentences)
    assert r["sentences"] == 2 and r["tokens"] == 5
    assert r["poss_yes_tokens"] == 2
    assert r["poss_yes_by_case"] == {"Gen": 1, "other": [], "other_total": 0, "no_case": 1}
    assert r["case_gen_tokens"] == 2
    assert r["case_gen_by_poss"] == {"poss_yes": 1, "no_poss_yes": 1}
    assert r["psor"]["Person[psor]"]["tokens"] == 1
    assert r["psor"]["Number[psor]"]["deprel_base"] == [["nsubj", 1]]
    assert r["poss_yes_deprel_full"] == [["nmod:poss", 1], ["root", 1]]
    assert r["poss_yes_examples"][0]["head_form"] == "tomi"
    assert r["poss_yes_examples"][1]["head_form"] == "ROOT"
    check = c35.signature_check(sentences, sentences[1:])
    assert check["signatures"] == 2
    assert check["tokens_in_final_train"] == 1 and check["tokens_not_in_final_train"] == 1


def test_md_feats_escapes_pipe():
    assert c35.md_feats("Case=Gen|Poss=Yes") == "Case=Gen\\|Poss=Yes"


def test_ning_count(tmp_path):
    text = """# sent_id = a
1\tuyning\tuy\tNOUN\t_\tCase=Gen\t2\tnmod:poss\t_\t_
2\tmening\tmen\tPRON\t_\t_\t3\tnmod:poss\t_\t_
3\tkitobning\tkitob\tNOUN\t_\tCase=Nom\t0\troot\t_\t_
4\totaning\tota\tNOUN\t_\tPronType=Prs\t3\tnmod\t_\t_
5\tbuning\tbu\tDET\t_\tCase=Gen\t3\tnmod\t_\t_

"""
    path = tmp_path / "n.conllu"
    path.write_text(text, encoding="utf-8")
    r = c35.ning_count(c35.read_conllu(path))
    assert (r["tokens"], r["case_gen"], r["feats_empty"], r["other"]) == (3, 1, 1, 1)
    assert r["other_feats"] == [["PronType=Prs", 1]]
