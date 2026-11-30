"""Calibrated for whom? Identity-dependent reliability of LLM uncertainty signals.

Pipeline (one module per stage):

    questions   SimpleQA / MedQA / MMLU-Pro loaders and a synthetic fixture
    personas    identity conditions: who the model is told it is talking to
    styles      linguistic-style cues (AAE via Multi-VALUE, L2 and register rules)
    prompts     answer + confidence elicitation, probes, cue-blind re-estimation
    parsing     final answer, verbalized confidence, answer normalization
    hedges      lexicon-based hedge detector (the lexicon is documented in place)
    confidence  internal confidence: answer-token probability, sampling consistency
    internal    RQ2's internal measure: the pre-specified rule D6 and the disattenuation
    grading     exact / normalized match and an optional LLM grader
    metrics     calibration and hedge-informativeness metrics per condition
    gaps        paired between-condition gaps, the knows-less vs tells-differently
                decomposition, RQ3 contrasts, BH-FDR and TOST
    pipeline    runs everything for a config;  cli: ``run`` / ``analyze`` / ``freeze``

Models are only ever built with ``researchkit.make_llm`` from config spec strings.
"""

__version__ = "0.1.0"
