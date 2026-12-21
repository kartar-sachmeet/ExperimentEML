import random
import re

import pytest
import torch

from experiments.eml_lm_scaling import transfer_memory as memory
from experiments.eml_lm_scaling.transfer_chain import TripleLM, advance
from experiments.eml_lm_scaling.transfer_challenge import challenge
from experiments.eml_lm_scaling.transfer_holdout import render
from experiments.eml_lm_scaling.transfer_language import sentences
from experiments.eml_lm_scaling.source_fit import formats


@pytest.mark.parametrize("sep", [*memory.SEPS,*memory.TEST.values()])
def test_memory_swap(sep):
    rng=random.Random(44)
    for _ in range(30):
        (p,a),(q,b)=memory.example(rng,128,(sep,))
        assert len(p)==len(q)==128 and p[-2:]==q[-2:]
        assert a!=b and sorted(p)==sorted(q)
        assert p[-1:]+sep+bytes([a]) in p
        assert q[-1:]+sep+bytes([b]) in q
        assert sum(i!=j for i,j in zip(p,q))==2


@pytest.mark.parametrize("model", [memory.LocalLM(1),memory.LocalLM(8),TripleLM()])
def test_causal_local_encoder(model):
    ids=torch.randint(256,(3,24))
    torch.testing.assert_close(model(ids)[:,12],model.recall(ids[:,:13]))
    a=model.encode(ids)
    assert a.size(-1)==48
    assert (a[:,0].abs().sum(-1)>0).all()


def test_trace_inputs_and_rendering():
    assert render(b"F>5;G>0;E>8;F?","reversed")==b"5<-F | 0<-G | 8<-E | from F?"
    old=torch.tensor([[1,2]])
    assert advance(old,torch.tensor([65])).tolist()==[[1,2,65,63]]


def test_sentences_are_unambiguous_and_disjoint():
    sets=[]
    for split in ("train","eval"):
        x,y=sentences(random.Random(17),100,split)
        assert x.shape==(200,128)
        sets.append(set())
        for row,label in zip(x.tolist(),y.tolist()):
            text=bytes(row).decode()
            facts,query=text.rsplit(".",1)
            answers=dict(re.findall(r"([A-H])[^A-H0-9]*([0-9])",facts))
            assert len(answers)==5 and ord(answers[re.search("[A-H]",query)[0]])==label
            sets[-1].add(re.sub("[A-H]","_",query))
        assert torch.equal(x[::2].sort().values,x[1::2].sort().values)
        assert (y[::2]!=y[1::2]).all()
    assert not sets[0]&sets[1]


def test_absent_key_and_update():
    x,y=challenge("missing")
    assert (y==ord("?")).all()
    assert not (x[:,:-1]==x[:,-1:]).any()
    x,y=challenge("update")
    for row,label in zip(x.tolist(),y.tolist()):
        text=bytes(row).decode()
        matches=re.findall(text[-1]+r" := (\d)",text)
        assert len(matches)==2 and matches[0]!=matches[1] and ord(matches[-1])==label


def test_preserve_reasoning_and_choices():
    answer,full=formats("gsm",dict(question="two?",answer="steps #### 2"))
    assert b"steps" not in answer and b"steps #### 2" in full
    answer,full=formats("aqua",dict(question="one?",options=["A)1","B)2"],correct="A",rationale="step"))
    assert b"A)1\nB)2" in answer and b"step\nA\n" in full
