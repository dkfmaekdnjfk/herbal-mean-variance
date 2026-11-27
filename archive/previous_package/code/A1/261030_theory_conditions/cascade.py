"""Independent dose/noise derivatives for a small three-layer cascade."""
from dataclasses import dataclass
import numpy as np


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def finite_gradient(function, point, step=1e-6):
    eye = np.eye(len(point)) * step
    return np.array([(function(point + e) - function(point - e)) / (2 * step)
                     for e in eye])


@dataclass
class Cascade:
    whc: np.ndarray
    wct: np.ndarray
    wtf: np.ndarray

    @property
    def noise_size(self):
        return self.whc.shape[1] + self.wct.shape[1] + 1

    def forward(self, h, noise):
        nc, nt = self.whc.shape[1], self.wct.shape[1]
        ac = self.whc.T @ h + noise[:nc]
        at = self.wct.T @ sigmoid(ac) + noise[nc:nc + nt]
        af = self.wtf @ sigmoid(at) + noise[-1]
        return float(sigmoid(af))

    def derivatives(self, h):
        ac = self.whc.T @ h
        c = sigmoid(ac)
        at = self.wct.T @ c
        t = sigmoid(at)
        af = self.wtf @ t
        f = sigmoid(af)
        dc = np.diag(c * (1 - c))
        dt = np.diag(t * (1 - t))
        df = float(f * (1 - f))
        qc = df * dc @ self.wct @ dt @ self.wtf
        qt = df * dt @ self.wtf
        noise_gradient = np.r_[qc, qt, df]
        dose_gradient = self.whc @ qc
        stack = np.vstack([self.whc.T, self.wct.T @ dc @ self.whc.T,
                           self.wtf @ dt @ self.wct.T @ dc @ self.whc.T])
        # This maps injected noise forward to all pre-activations.
        nc, nt = len(ac), len(at)
        injection = np.block([
            [np.eye(nc), np.zeros((nc, nt)), np.zeros((nc, 1))],
            [self.wct.T @ dc, np.eye(nt), np.zeros((nt, 1))],
            [self.wtf @ dt @ self.wct.T @ dc,
             self.wtf @ dt, np.ones(1)]])
        return noise_gradient, dose_gradient, stack, injection, df
