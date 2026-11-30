"""
Adaptive Gamma Controller supporting both research formulations verbatim:

1. Multiplicative controller (default from sadproject.ipynb):
       g_old(Q, H) = sigmoid(2 * Q * H - 1)
       gamma_old   = 0.1 + 0.6 * g_old(Q, H)

2. Additive controller (experimental comparison formulation):
       g_add(Q, H) = sigmoid(Q + H - 1)
       gamma_add   = 0.1 + 0.6 * g_add(Q, H)

Also supports controlled baseline/ablation configurations:
  - relevance_only   (gamma = 0.0)
  - fixed_gamma      (gamma = fixed_gamma_val, default 0.4)
  - skip_only        (H forced to 1.0 under multiplicative controller)
  - homogeneity_only (Q forced to 1.0 under multiplicative controller)
"""

from dataclasses import dataclass
import math


def sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


@dataclass(frozen=True)
class ControllerOutput:
    controller_type: str
    q_value: float
    h_value: float
    g_value: float
    gamma: float
    formula: str
    explanation: str


class AdaptiveDiversityController:
    def __init__(
        self,
        alpha: float = 2.0,
        beta: float = -1.0,
        gamma_min: float = 0.1,
        gamma_max: float = 0.7,
    ):
        self.alpha = alpha
        self.beta = beta
        self.gamma_min = gamma_min
        self.gamma_max = gamma_max

    def compute_multiplicative(self, q_val: float, h_val: float) -> ControllerOutput:
        g_u = sigmoid(self.alpha * (q_val * h_val) + self.beta)
        gamma = self.gamma_min + (self.gamma_max - self.gamma_min) * g_u
        explanation = self._describe_state(q_val, h_val, gamma, "multiplicative")
        return ControllerOutput(
            controller_type="multiplicative",
            q_value=q_val,
            h_value=h_val,
            g_value=g_u,
            gamma=gamma,
            formula="g_old(Q,H) = sigmoid(2*Q*H - 1); gamma = 0.1 + 0.6 * g_old(Q,H)",
            explanation=explanation,
        )

    def compute_additive(self, q_val: float, h_val: float) -> ControllerOutput:
        g_u = sigmoid(q_val + h_val + self.beta)
        gamma = self.gamma_min + (self.gamma_max - self.gamma_min) * g_u
        explanation = self._describe_state(q_val, h_val, gamma, "additive")
        return ControllerOutput(
            controller_type="additive",
            q_value=q_val,
            h_value=h_val,
            g_value=g_u,
            gamma=gamma,
            formula="g_add(Q,H) = sigmoid(Q + H - 1); gamma = 0.1 + 0.6 * g_add(Q,H)",
            explanation=explanation,
        )

    def compute(
        self,
        q_val: float,
        h_val: float,
        controller_type: str = "multiplicative",
        fixed_gamma_val: float = 0.4,
    ) -> ControllerOutput:
        mode = controller_type.lower().strip()
        if mode in ("multiplicative", "adaptive"):
            return self.compute_multiplicative(q_val, h_val)
        if mode == "additive":
            return self.compute_additive(q_val, h_val)
        if mode == "relevance_only":
            return ControllerOutput(
                controller_type="relevance_only",
                q_value=q_val,
                h_value=h_val,
                g_value=0.0,
                gamma=0.0,
                formula="gamma = 0.0 (diversity penalty disabled)",
                explanation="Pure relevance baseline: category overlap penalty is turned off (gamma = 0.0).",
            )
        if mode in ("fixed_gamma", "fixed_diversity"):
            return ControllerOutput(
                controller_type="fixed_gamma",
                q_value=q_val,
                h_value=h_val,
                g_value=(fixed_gamma_val - self.gamma_min) / (self.gamma_max - self.gamma_min),
                gamma=fixed_gamma_val,
                formula=f"gamma = {fixed_gamma_val:.2f} (constant fixed diversity weight)",
                explanation=f"Static diversity baseline applying constant gamma = {fixed_gamma_val:.2f} regardless of user skips or repetition.",
            )
        if mode == "skip_only":
            out = self.compute_multiplicative(q_val, 1.0)
            return ControllerOutput(
                controller_type="skip_only",
                q_value=q_val,
                h_value=h_val,
                g_value=out.g_value,
                gamma=out.gamma,
                formula="g(Q, 1.0) = sigmoid(2*Q - 1); gamma = 0.1 + 0.6 * g",
                explanation="Ablation mode: homogeneity bypassed (H fixed to 1.0); gamma responds only to recent skip severity Q(u).",
            )
        if mode == "homogeneity_only":
            out = self.compute_multiplicative(1.0, h_val)
            return ControllerOutput(
                controller_type="homogeneity_only",
                q_value=q_val,
                h_value=h_val,
                g_value=out.g_value,
                gamma=out.gamma,
                formula="g(1.0, H) = sigmoid(2*H - 1); gamma = 0.1 + 0.6 * g",
                explanation="Ablation mode: skip signal bypassed (Q fixed to 1.0); gamma responds only to recent category homogeneity H(u).",
            )
        raise ValueError(f"Unsupported controller_type: {controller_type}")

    @staticmethod
    def _describe_state(q_val: float, h_val: float, gamma: float, mode: str) -> str:
        if q_val >= 0.6 and h_val >= 0.6:
            return (
                f"High recent skip severity (Q={q_val:.2f}) combined with high category repetition (H={h_val:.2f}). "
                f"The {mode} controller raises gamma to {gamma:.4f} to penalize repeated categories and diversify the Top-5 slate."
            )
        if q_val >= 0.6 and h_val < 0.6:
            return (
                f"Elevated skip severity (Q={q_val:.2f}) but low category repetition (H={h_val:.2f}). "
                f"The {mode} controller sets moderate gamma={gamma:.4f}, treating skips primarily as item-level mismatch rather than repetition fatigue."
            )
        if q_val < 0.6 and h_val >= 0.6:
            return (
                f"High category repetition (H={h_val:.2f}) with low skip severity (Q={q_val:.2f}), suggesting user engagement with the current topic. "
                f"The {mode} controller outputs gamma={gamma:.4f} to avoid aggressively disrupting an enjoyed streak."
            )
        return (
            f"Low skip severity (Q={q_val:.2f}) and diverse recent history (H={h_val:.2f}). "
            f"The {mode} controller keeps gamma low at {gamma:.4f}, prioritizing relevance."
        )
