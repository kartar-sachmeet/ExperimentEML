"""Numerical interface. All measurements are local to one observation."""
from dataclasses import dataclass
from typing import Protocol
import numpy as np

@dataclass(frozen=True)
class CoordinateSystem:
    axes: tuple[str,...]
    unit: str = "index"

@dataclass(frozen=True)
class UniversalToken:
    v: np.ndarray
    x: tuple
    s: float = 1.
    p: float | None = None
    c: float | None = None

@dataclass
class TokenSequence:
    coordinates: CoordinateSystem
    tokens: list[UniversalToken]
    def pool(self):
        return np.sum([t.v for t in self.tokens], axis=0)

class ModalityTokenizer(Protocol):
    def __call__(self, observation) -> TokenSequence: ...

@dataclass
class InformationSignature:
    distinct: int
    ceiling: float
    recoverable: list

@dataclass
class ExperimentResult:
    seed: int
    arms: dict
    audit: dict

def unit(x):
    return x / np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)

def sphere(x):
    pairs = x.reshape(*x.shape[:-1],-1,2)
    r2 = (pairs**2).sum(-1,keepdims=True)
    return (np.concatenate([2*pairs,r2-1],axis=-1)/(1+r2)).reshape(*x.shape[:-1],-1)

class EMLTokenProcessor:
    def __call__(self,x):
        # EML(x,exp(1)) with a stable small argument
        return np.expm1(np.clip(x,-8,8))

@dataclass
class SharedLatentSpace:
    width: int = 192
    def encode(self,x,mode="B"):
        x = unit(x)*3
        if mode == "sphere":
            x = sphere(x)-sphere(np.zeros_like(x))
        if mode == "log":
            x = np.sign(x)*np.log1p(abs(x))
        if mode == "polar":
            z = x[:,::2]+1j*x[:,1::2]
            x = np.stack([np.log1p(abs(z)), np.cos(np.angle(z))*(z!=0),
                          np.sin(np.angle(z))*(z!=0)],-1).reshape(len(x),-1)
        return unit(EMLTokenProcessor()(x))

class AlignmentOperator:
    def __init__(self,x,y,l2=.05):
        self.mean = x.mean(0)
        self.bias = y.mean(0)
        u = x-self.mean
        self.w = np.linalg.solve(u.T@u+l2*np.eye(x.shape[1]),u.T@(y-self.bias))
    def __call__(self,x):
        return (x-self.mean)@self.w+self.bias
    @property
    def parameters(self):
        return self.w.size+self.bias.size

class ReconstructionOperator(AlignmentOperator):
    """Ridge decoder of pooled measurements."""

class HardwareTokenFormat:
    width = 1536
    @staticmethod
    def address(i):
        if not 0 <= i < 151936:
            raise ValueError("prompt id")
        return 0x10000000 + 1536*i
    def pack(self,x):
        if x.shape[-1]!=self.width or not np.isfinite(x).all() or np.max(abs(x))>=2**31:
            raise ValueError("Q32.32 input")
        return np.rint(x.astype(float)*2**32).astype('<i8').tobytes()
