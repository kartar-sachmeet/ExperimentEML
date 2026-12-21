# Zero-Multiplier EML-LM Assistant Outputs (`LogMuP_PureEML_LM_ShiftAdamW`, `N = 99,456`)

- **Architecture**: `LogMuP_PureEML_LM_ShiftAdamW` (`0` `*` multiplications in EML silicon datapath)
- **Parameters (`N_total`)**: `99,456` (`d=64, h=128, L=2, H=4`)
- **Held-Out Exact Key Accuracy**: `4 / 16` (`25.0%`)
- **Hardware Envelope Audit**: `{"multiplications_in_eml_form": 0, "sinh2_layer_invocations_audited": 13, "max_signed_exp_arg_z": 3.262093, "min_signed_exp_arg_z": -7.688154, "max_exp_value": 26.1041, "mode2_q8_24_saturation_ceiling": 128.0, "non_saturating_q8_24_verified": true, "gate0_pole_violations": 0}`

## Sample Assistant Transcripts

### Prompt 1 (`arithmetic`, key_matched=`False`)
**User:** Compute 21 + 53 and state the exact integer result.

**EML-LM Assistant:** Step 1: Evaluate 77 + 82 = 13. Answer: 110

*(Reference target: `Answer: 74` | End-token stop: `True` | Mean confidence: `0.8761`)*

### Prompt 2 (`compositional_binding`, key_matched=`True`)
**User:** Given beta = 51, sigma = 17, alpha = 38, what value is bound to sigma?

**EML-LM Assistant:** From the bindings, sigma is assigned 70. Answer: 17

*(Reference target: `Answer: 17` | End-token stop: `True` | Mean confidence: `0.9497`)*

### Prompt 3 (`symbolic_eml`, key_matched=`False`)
**User:** Evaluate eml(0, 1) + 28 using eml(x, y) = exp(x) - ln(y).

**EML-LM Assistant:** Since exp(0) - ln(1) = 1 - 0 = 1, adding 16 gives 17. Answer: 17

*(Reference target: `Answer: 29` | End-token stop: `True` | Mean confidence: `0.9509`)*

### Prompt 4 (`architecture_qa`, key_matched=`True`)
**User:** What is the universal EML operator?

**EML-LM Assistant:** The universal EML operator is eml(x, y) = exp(x) - ln(y), which forms a complete single-gate continuous basis without hardware multipliers.

*(Reference target: `exp(x) - ln(y)` | End-token stop: `True` | Mean confidence: `0.9853`)*

### Prompt 5 (`arithmetic`, key_matched=`False`)
**User:** Compute 88 - 61 and state the exact integer result.

**EML-LM Assistant:** Step 1: Evaluate 86 - 17 = -1. Answer: -36

*(Reference target: `Answer: 27` | End-token stop: `True` | Mean confidence: `0.8778`)*

### Prompt 6 (`compositional_binding`, key_matched=`False`)
**User:** Given beta = 37, theta = 34, gamma = 57, what value is bound to gamma?

**EML-LM Assistant:** From the bindings, omega is assigned 71. Answer: 11

*(Reference target: `Answer: 57` | End-token stop: `True` | Mean confidence: `0.9385`)*

### Prompt 7 (`symbolic_eml`, key_matched=`False`)
**User:** Check Gate-0 domain safety for eml(2, 10).

**EML-LM Assistant:** The logarithm argument is y = -1, so Gate-0 status is TRAP (y <= 0).

*(Reference target: `SAFE (y > 0)` | End-token stop: `True` | Mean confidence: `0.9736`)*

### Prompt 8 (`architecture_qa`, key_matched=`False`)
**User:** How does LogMuP_PureEML_LM avoid hardware multipliers in linear projections?

**EML-LM Assistant:** It expands projections via hyperbolic prostaphaeresis: exp(w+ + + x) - exp(w+ - + x) + exp(w- + + x) + exp(w- + - x) + exp(w- + - x) + - exp(w- + x) + - exp(w- + x) + + exp(w- + -

*(Reference target: `zero multiplications` | End-token stop: `False` | Mean confidence: `0.9282`)*

### Prompt 9 (`arithmetic`, key_matched=`False`)
**User:** Compute 91 + 43 and state the exact integer result.

**EML-LM Assistant:** Step 1: Evaluate 77 + 82 = 13. Answer: 110

*(Reference target: `Answer: 134` | End-token stop: `True` | Mean confidence: `0.8754`)*

### Prompt 10 (`compositional_binding`, key_matched=`False`)
**User:** Given omega = 88, beta = 44, gamma = 43, what value is bound to gamma?

**EML-LM Assistant:** From the bindings, omega is assigned 87. Answer: 87

*(Reference target: `Answer: 43` | End-token stop: `True` | Mean confidence: `0.9373`)*

### Prompt 11 (`symbolic_eml`, key_matched=`False`)
**User:** Express exp(w) using a single EML gate.

**EML-LM Assistant:** Sind|>
Since Eva 1: Evaluate 77 - 10 = 1. Answer: 10

*(Reference target: `eml(w, 1)` | End-token stop: `True` | Mean confidence: `0.9085`)*

### Prompt 12 (`architecture_qa`, key_matched=`True`)
**User:** Why did naive outer-ln Signed4 EML transformers stop scaling with model width?

**EML-LM Assistant:** Derrida Random Energy Model Gibbs delocalization shrinks output variance as O(1/d), pushing gradients below AdamW epsilon while uniform softmax signs cance-glons muons mare musilal

*(Reference target: `Gibbs delocalization` | End-token stop: `False` | Mean confidence: `0.9827`)*

### Prompt 13 (`arithmetic`, key_matched=`False`)
**User:** Compute 89 - 70 and state the exact integer result.

**EML-LM Assistant:** Step 1: Evaluate 86 - 17 = -1. Answer: -36

*(Reference target: `Answer: 19` | End-token stop: `True` | Mean confidence: `0.8787`)*

### Prompt 14 (`compositional_binding`, key_matched=`False`)
**User:** Given delta = 49, omega = 60, beta = 16, what value is bound to omega?

**EML-LM Assistant:** From the bindings, omega is assigned 87. Answer: 87

*(Reference target: `Answer: 60` | End-token stop: `True` | Mean confidence: `0.9331`)*

### Prompt 15 (`symbolic_eml`, key_matched=`False`)
**User:** Evaluate eml(0, 1) + 30 using eml(x, y) = exp(x) - ln(y).

**EML-LM Assistant:** Since exp(0) - ln(1) = 1 - 0 = 1, adding 16 gives 1. Answer: 17

*(Reference target: `Answer: 31` | End-token stop: `True` | Mean confidence: `0.9511`)*

### Prompt 16 (`architecture_qa`, key_matched=`True`)
**User:** How many DSP48E2 multiplier blocks are used in the EML VU47P training and inference RTL?

**EML-LM Assistant:** Exactly 0 DSP48E2 blocks and 0 MULT18X18D blocks are used used across all synthesized and routed EML cores.

*(Reference target: `0 DSP48E2` | End-token stop: `True` | Mean confidence: `0.9836`)*

