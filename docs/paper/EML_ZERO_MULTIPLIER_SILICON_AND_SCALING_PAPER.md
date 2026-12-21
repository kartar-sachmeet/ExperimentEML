# Zero-Multiplier Neural Scaling and Wavefront Silicon from the Operator $e^x-\ln y$

ExperimentEML Collaboration

## Abstract

Can a byte language model improve with width when its target datapath lacks a variable multiplier? A direct log-sum-exp projection loses coordinate sensitivity as its input dimension grows. We replace it with a signed difference of exponentials whose initialization preserves signal variance, and evaluate the change across 25,056 to 100,000,064 trainable parameters. Joint parameter-and-data fits explain a fraction 0.9766 of validation-loss variance with IEEE AdamW and 0.9814 with a hardware-compatible dyadic optimizer. The paired exponent interval lies inside a prespecified equivalence margin. A separate implementation study connects the operator to finite-precision wavefront inference, reverse accumulation and HBM-resident updates. A precision sweep explains why cancellation can change the domain of a downstream logarithm. Vendor routes establish resource and timing costs for small clusters. Cycle simulations test training and memory ordering. A counter model projects an ASIC energy advantage under explicit arithmetic, memory and utilization assumptions. The scaling runs used GPUs. In a separate CPU experiment, signed-log inference with pretrained Qwen weights preserved 16 first-token choices and 28 greedy continuation decisions. A fixed-point range audit found that 79 of 336 attention heads exceeded the signed term limit even on unmasked pairs.

## Introduction

A multiplier-free instruction set settles a question about expressibility. It leaves open two engineering questions. Does the resulting parameterization expose distinguishable directions to a gradient update as width increases? Once expressed as a graph, can those directions be evaluated with a useful initiation interval, numerical precision and memory schedule? A language model can fail the first test while its processing element passes every bit-exact comparison. Conversely, a successful loss curve provides little evidence that the graph fits a particular memory or clock budget.

We study these questions with a common primitive, $\mathrm{eml}(x,y)=\exp(x)-\ln(y)$ for $y>0$. Parameters live in log space. An exponential of a sum can therefore realize the action of a coefficient on an activation using additions, table lookups and shifts. Two nearly equal exponential terms can also cancel. The consequences depend on where their difference goes. Cancellation at a logit perturbs a loss. Cancellation at the input of a logarithm can turn a valid program into a domain trap. A single error statistic cannot characterize both cases.

The evidence spans different levels of abstraction. The historical Lean release records 4,382 declarations with sorry count 0. The kernel establishes statements under their domain hypotheses. A separate finite-word proof concerns the guard that marks invalid inputs. The training design maps to DSP48E2 count 0, and the signed-LNS ECP5 mapping has MULT18X18D count 0. The integrated trainer also has 0 pre-mapping multiply cells. The audited ring datapath contains 0 active RTL multiplication operators. These observations concern arithmetic on the selected datapaths. Parameter counting, host address calculations, GPU simulation and statistical estimation have different contracts.

The central comparison is between two parameterizations of the same width ladder. Campaign I supplies the failure case. Campaign II changes the projection, normalization and width-dependent training recipe while preserving parameter parity with the dense control. A paired optimizer comparison holds the new forward map fixed. In hardware we distinguish a general atomic EML lane from a fused lane that recognizes repeated terms. Both can avoid multipliers, but their operation counts differ substantially. Our comparison carries the unit of work through to the energy calculation.

### Relation to prior work

Odrzywołek constructs elementary arithmetic and transcendental functions from the binary EML gate and the unit constant. This gives a compiler a target instruction set, but expression depth and cancellation still determine whether a compiled program is practical at finite precision. Khovanskii's fewnomial theory likewise relates the complexity of a real zero set to the structure of its defining expressions under explicit hypotheses. We use domain witnesses to study whether rounding can change the sign of the argument of a downstream logarithm. [odrzywolek2026](#ref-odrzywolek2026) [khovanskii1991](#ref-khovanskii1991)

Kaplan et al. measured how language-model loss depends on parameters, tokens and training compute. The additive Chinchilla fit lets us ask which dependence survives a change in arithmetic. The fixed-budget slice isolates variation along the parameter ladder. The joint fit uses repeated token checkpoints without treating them as independent training runs. [kaplan2020](#ref-kaplan2020) [hoffmann](#ref-hoffmann)

Miyashita et al. encoded CNN weights and activations on a logarithmic grid so that products could be issued as shifts. AdderNet changes the similarity function itself, using a negative sum of absolute differences between inputs and filters. Our hyperbolic projection retains an exact real-arithmetic product of two signed differences. Expanding the product gives a schedule of exponential terms whose backward pass can reuse their values. Quantization and cancellation then enter through the chosen word format. [miyashita2016](#ref-miyashita2016) [addernet2020](#ref-addernet2020)

BitNet b1.58 constrains effective weights to $\{-1,0,+1\}$. Its dot products use signed activation sums, with per-token activation scales retained separately from the low-bit activation codes. EML keeps continuously learned log-weights and implements the forward terms and local adjoints with table arithmetic. The training fixtures additionally test multiplier-free optimizer updates. These are distinct mechanisms for reducing arithmetic cost, and the results here give no matched time or accuracy comparison with BitNet. [bitnet2024](#ref-bitnet2024)

LNS-Madam co-designs a logarithmic representation and a multiplicative weight update. Its conversion and partial-sum costs motivate separating the representation of a single product from the cost of reducing many such products. Here the parameterization itself changes between campaigns, and the paired intervention keeps the forward model fixed while varying the optimizer. These experiments isolate a scaling question that a demonstration of low-precision training on one architecture cannot answer. [lns](#ref-lns)

FINN exploits binary neural operations and heterogeneous streaming stages on reconfigurable logic. In an EML program the dependency graph can change with the workload. Broadcasting a common program to interleaved contexts shares instruction storage, but all live contexts require addressable numerical state. The resulting tradeoff is between arithmetic latency, memory ports and storage per context. The wider mantissa experiment tests one consequence of placing this state in programmable-width memory. [finn](#ref-finn)

## From the operator to a trainable projection

Logarithmic arithmetic offers a convenient representation of a positive product. Subtraction restores signed values, and accumulating terms then requires attention to both sign and dynamic range. The original Signed4 construction uses log-sum-exp (LSE) reductions to combine positive contributions before subtracting branches. Its attraction is numerical stability. Subtracting the maximum before exponentiating keeps a long reduction within range. Its drawback appears in the derivative with respect to an individual log-weight. Write $m=d/2$, let $u_k$ combine a log-weight and an input, and define

$$
F(u)=\ln\sum_{k=1}^m e^{u_k},\qquad p_k=\frac{e^{u_k}}{\sum_i e^{u_i}}.
$$

Then $\partial F/\partial u_k=p_k$ and $\sum_k p_k=1$. A wider row distributes a fixed amount of derivative mass among more coordinates. One way to escape dilution is to concentrate most mass in a small set of coordinates. This depends on the distribution of logits. At the fixed dispersion used at initialization, widening the row supplies more ordinary terms along with its extreme values. The denominator grows while many coordinates continue to participate. Derrida's random-energy model supplies the high-temperature Gibbs analogy. The corpus experiments probe a finite neural network with correlated inputs and learned weights. [derrida](#ref-derrida)

### Variance and the optimizer gauge

For independent positive terms $a_k=e^{u_k}$ with finite first and second moments, let $\bar a$ be their sample mean. The identity $F=\ln m+\ln\bar a$ and a first-order expansion about $\mathbb E[a]$ give a variance estimate

$$
\operatorname{Var}(F)\simeq\frac{\operatorname{Var}(a)}{m\,\mathbb E[a]^2}.
$$

In a signed difference the common log-width offset cancels. Across-token fluctuations can thus shrink as $O(1/d)$. The calculation requires weak dependence or control of the covariance sum. Shared token features and correlations between branches change the prefactor and may change the rate. A corresponding diagnostic is the inverse participation ratio $\sum_k p_k^2$. When mass is diffuse, a unit-variance independent perturbation of each logit induces a much smaller perturbation of the output. This mechanism acts before an optimizer chooses a step.

At fixed initialization dispersion 0.35, a delocalized branch averages over a growing number of inputs. At the largest rung, a short-context initialization probe places 100.0% of first-query gradients, 100.0% of first-key gradients and 99.9999% of first-up gradients strictly below the optimizer stabilizer $\epsilon=2^{-24}$. Query and key affect loss through a score involving both streams. If both streams vary little across examples, this extra path can suppress their gradients even more strongly than the value path. The probe describes initialization on a specified slice. Fractions measured there do not establish that each coordinate stays frozen throughout training.

There is a second source of lost selectivity even above the stabilizer. Suppose the gradient for column $k$ of row $j$ is approximately $G_j p_{j,k}$ across successive minibatches, with $p_{j,k}>0$ nearly stationary. The first moment scales with $p_{j,k}$ and the second with its square. Their ratio cancels that factor wherever the stabilizer is negligible. Nearly equal updates across columns then translate the entire row. Since $F(u+c\mathbf{1})=F(u)+c$, such a step changes a bias-like coordinate without substantially changing attention to individual inputs. AdamW's decoupled shrinkage remains a separate contribution. Below the stabilizer the division attenuates small gradients directly. These are distinct regimes of the same update. [adam](#ref-adam)

### A failed gain intervention

A gain after the outer logarithm is cheap in hardware. A dyadic gain changes only a shift. The matched probe raises initial loss from 5.54 nats in the ungained configuration to 21.87 in the native gained run. Query and key clear the stabilizer, yet 94.7% of readout weight gradients remain below it. The counterexample distinguishes increasing an internal gradient norm from preserving a usable distribution of logits. At this gain finite-precision evaluation order also changes quantitative gradient norms, so threshold crossings are a more portable diagnostic than the largest individual gradient.

Reference-coordinate normalization introduces a further coupling. In column-vector convention its linear map is $P=I-\mathbf{1}e_1^\top$. Every output channel inherits noise in the reference. The transpose convention used for row data gives $I-e_1\mathbf{1}^\top$. Both maps have spectral norm $\sqrt d$. This growth comes from an oblique projection. Subtracting a common scalar preserves translation invariance, but the choice of scalar determines which perturbations get broadcast. A replacement needs to address this mechanism separately from the scale of the projections.

**Campaign I at its final budget of 524,288 training bytes. Entries are seed-mean validation NLL in nats per byte.**

| Parameters | Signed4 IEEE | Signed4 Shift | Dense fixed |
| --- | --- | --- | --- |
| 25,056 | 2.6986 | 2.6986 | 2.8253 |
| 100,064 | 2.7114 | 2.7114 | 2.5125 |
| 399,988 | 2.7112 | 2.7112 | 2.3394 |
| 1,599,984 | 2.7527 | 2.7527 | 2.2221 |
| 6,400,112 | 2.8126 | 2.8126 | 2.2500 |
| 24,999,072 | 2.8858 | 2.8855 | 2.3562 |
| 100,000,064 | 3.0658 | 3.0669 | 2.6851 |

Campaign I contains 252 checkpoint observations. The median absolute IEEE/Shift difference over matched Campaign I checkpoints is 1.4e-07 nats. The fixed-budget table shows the progression across the entire ladder. The smallest naive model already has a lower final-budget loss than the largest. Changing the optimizer produces a closely tracking trajectory. An interpretation based solely on the hardware optimizer degrading with size is therefore inconsistent with the IEEE control. The result motivates changing the representation. Fitting a declining parameter power law to this endpoint ordering would mask the phenomenon of interest.

## A signed hyperbolic alternative

The new projection, LogMuP_Sinh2 in LogMuP_PureEML_LM, represents a signed coefficient by the difference of two positive coefficients. Squash an input to $t=2\exp[-\operatorname{softplus}(-x)]-1$. This is odd in $x$, lies between minus one and one, and its derivative at the origin is finite. For one input and output coordinate define

$$
h(w,t)=e^{w+t}-e^{w-t}.
$$

$$
y_j=b_j+\sum_k\big[h(w^+_{jk},t_k)-h(w^-_{jk},t_k)\big].
$$

Factoring gives $(e^{w^+}-e^{w^-})(e^t-e^{-t})$. This hyperbolic prostaphaeresis identity has two execution plans. GPU training computes the factors once and contracts them with dense linear algebra. A custom lane issues the exponentials of sums and differences and accumulates with their prescribed signs. The equality holds over the reals. Factoring changes cancellation and rounding in finite precision. It also changes reuse, so counting multiplies in a GPU trace yields the wrong cost for the target graph.

Removing the outer logarithm changes the derivative with respect to a log-weight. Its sign now depends on the sign of the input and on the chosen branch. A column receiving positive and negative token features need not share the temporal gradient profile of its neighbors. The coefficient scale is also free to decrease continuously with width. In each group of fan-in $m$, let $R$ count the residual branches being scaled. The initialization assigns the common log scale

$$
\mu_w=-\tfrac12\ln m-\tfrac12\ln R-\mathbf{1}_{\rm output}\ln 2.
$$

Positive and negative branches share a random base and receive opposite perturbations. Their difference has a centered signed component while each exponential retains the width scale. For centered, weakly dependent contributions, summing $m$ terms whose individual coefficients scale as $m^{-1/2}$ gives order-one variance. Multiplying residual output scale by $R^{-1/2}$ distributes the variance budget across depth. Query, key and value projections use their own branch settings. The depth correction applies to paths returning to the residual stream. This is a width-dependent initialization inspired by maximal update parameterization. The empirical sweep tests its consequences for this model family. [yang](#ref-yang)

Before projecting, the network subtracts a symmetric log-domain midpoint. With $F$ the log-sum-exp over channels,

$$
C(x)=x-\tfrac12\big(F(x)-F(-x)\big)\mathbf{1}.
$$

A common translation of the input shifts the midpoint by precisely the same amount. At equal coordinates, the derivative of that midpoint distributes uniformly over channels. Away from equality it becomes the average of two softmax weight vectors, one favoring the largest values and the other the smallest. Extreme inputs can still make the midpoint sensitive to particular channels. The construction removes the permanently privileged reference channel while retaining an implementable reduction.

The language model applies centered projections to queries, keys and values. The score contracts signed hyperbolic features, includes a dyadic head scale, and adds a causal lag bias. A normalized mixture of transformed values returns to the residual stream. A second centered projection, softplus and down-projection complete the block. The embedding and byte readout count toward total parameters. Holding this total fixed is important because the signed branches use paired weights and the implementation groups input and output coordinates. Counting each expanded exponential as an independent trainable weight would overstate model size.

### Range and atomic lowering

The Mode-2 interface emits a signed Q8.24 exponential term. The implementation clamps weights between $-10.0$ and 3.3. Since $|t|<1$, the relevant inequality is $w\pm t<3.3+1$. Thus $e^{w\pm t}<74.2<128$. Negative exponents can have a larger absolute magnitude, so an absolute bound on the argument would be false. At the nearby audit input 4.30685 the decoded lane result is 74.2066. That witness lies above the mathematical maximum argument reached by the clamped weight formula. It exercises the available headroom. Fitting an individual exponential into a word leaves open the width of the signed reduction and the error incurred when two large terms nearly cancel. This bound depends on the training parameterization. It does not extend to unrestricted pretrained activations.

A compiler can lower even the auxiliary additions and sign operations to atomic EML gates with constants. For the audited micro-slice, the node census contains only variable leaves, the unit constant and EML nodes. Across the recorded initializations the maximum absolute difference from the fp64 reference is approximately 8.32667e-15. The audit observes no invalid logarithm in these runs. The identities used to construct a half or an anchored addition have their own positive-log and finite-exponential preconditions. The audit constructs failing values outside the sampled range, including a reachable problematic head-score range. An empirical error certificate for this slice cannot discharge these obligations in arbitrary full-width execution.

### The hardware optimizer as a paired intervention

ShiftAdamW maintains a first moment, a second moment and a decoupled shrinkage update. A decay $1-2^{-k}$ can be applied by subtracting a shifted copy and adding the correspondingly shifted observation. Log-domain tables handle magnitude operations for the second moment and the adaptive denominator. The implementation also fixes rounding, zero handling, bias correction and the schedule of table reads. These details matter when a gradient falls below a representable update. Replacing a floating expression with an algebraically equivalent host expression can give different words after a multi-step recurrence.

Write $A(u,v)=\mathrm{add}_{\rm ftz}(u,v)$ for a binary32 add with subnormal results flushed to zero below $2^{-126}$. Let $S_k(u)=\mathrm{scale}(u,k)$ subtract $k$ from a normal word's biased exponent, flushing to zero on underflow. The hats $H$ and $E$ denote the core's approximate base-two logarithm of a magnitude and its antilogarithm. The signed Q10.24 log coordinate has 24 fractional bits. Base and slope ROMs use a 10-bit address and a 12-bit interpolation fraction. The arithmetic order below follows the registers in champion_adamw_unit.v.

$$
m_t=A\!\left(A(m_{t-1},-S_3(m_{t-1})),\, S_3(g_t)\right).
$$

$$
s_t=E\!\left(H(|g_t|)\ll 1\right),
$$

$$
v_t=A\!\left(A(v_{t-1},-S_5(v_{t-1})),\, S_5(s_t)\right).
$$

The recurrences give $\beta_1=1-2^{-3}=7/8$ and $\beta_2=1-2^{-5}=31/32$. Let $i=\min(t,1023)$ select the two log-domain bias-correction ROM entries. An arithmetic right shift halves the corrected log variance before the antilogarithm. The stabilizer is added after this conversion back to binary32.

$$
d_t=A\!\left(E\!\left((H(v_t)+b_{2,i})\gg 1\right),\,2^{-24}\right).
$$

$$
\ell_t=H(|m_t|)+b_{1,i}-H(d_t),
$$

$$
\Delta_t=\operatorname{sgn}(m_t)\,E\!\left(\ell_t-(s_{\rm lr}\ll24)\right),
$$

$$
w_t=A\!\left(A(w_{t-1},-S_{k_{\rm wd}}(w_{t-1})),\,-\Delta_t\right).
$$

Here $s_{\rm lr}=-\log_2(\mathrm{lr})$ and the campaign uses $k_{\rm wd}=17$. The sign in the update is copied as a bit. The exponential unit has a zero bypass keyed to its source word. A zero or subnormal $g_t$, $v_t$ or $m_t$ forces the corresponding squared magnitude, root term or step to zero. Thus $H(0)$ never needs a mathematical value. The integrated trainer fixture has its own shrinkage setting.

The campaign emulates the binary32 barrel implementation. Signed-LNS is a separate training core with a different encoding. A bit-exact word comparison within each encoding and a comparison of validation exponents across optimizer variants answer different questions. The first detects an implementation error on a fixed trace. The second asks whether replacing the update changes the observed scaling behavior of the language model across a grid. A successful trace alone has no statistical power over training seeds. Conversely, two models may have comparable loss while disagreeing on many weight words.

## Experimental design and scaling results

The corpus uses raw bytes, with context length 128, batch size 16 and a fixed validation stream of 16,384 target bytes. A document-level audit checks split identity and exact cross-split substrings of length 63. This test addresses literal reuse. Topic overlap and dependence among adjacent bytes survive decontamination. Validation NLL measures next-byte prediction on this distribution. It is sensitive to byte encoding and cannot be compared directly to subword perplexity from a different tokenizer. Bits per byte would equal NLL divided by $\ln 2$.

Campaign II comprises 252 checkpoints. Each architecture uses the same size ladder, token budgets and seeds. Successive budgets are checkpoints on a trajectory, so treating every measured loss as an independent fit replicate would artificially narrow uncertainty. Width, feed-forward size and depth change together along the ladder. The parameter exponent describes this joint design path. It does not identify a partial effect of width at fixed depth, or an optimum allocation of parameters between attention and feed-forward layers.

**Parameter-matched ladder. Entries are mean and population SD over the recorded seeds, in nats per byte. Campaign II uses 1,048,576 bytes. The final column is the fixed-LR Campaign I reference at 524,288 bytes.**

| Parameters | Width/FF/depth/heads | EML IEEE | EML Shift | Dense scaled | Dense fixed (I) |
| --- | --- | --- | --- | --- | --- |
| 25,056 | 32/64/1/4 | 2.4873 $\pm$ 0.0069 | 2.4873 $\pm$ 0.0069 | 2.5999 $\pm$ 0.0097 | 2.8253 $\pm$ 0.0099 |
| 100,064 | 60/164/2/4 | 2.3873 $\pm$ 0.0279 | 2.3866 $\pm$ 0.0238 | 2.4883 $\pm$ 0.0218 | 2.5125 $\pm$ 0.0052 |
| 399,988 | 96/412/3/4 | 2.3400 $\pm$ 0.0185 | 2.3323 $\pm$ 0.0078 | 2.4246 $\pm$ 0.0060 | 2.3394 $\pm$ 0.0123 |
| 1,599,984 | 200/532/4/4 | 2.2395 $\pm$ 0.0161 | 2.2410 $\pm$ 0.0132 | 2.4280 $\pm$ 0.0108 | 2.2221 $\pm$ 0.0044 |
| 6,400,112 | 344/816/6/4 | 2.2204 $\pm$ 0.0044 | 2.2301 $\pm$ 0.0020 | 2.4277 $\pm$ 0.0061 | 2.2500 $\pm$ 0.0131 |
| 24,999,072 | 544/1748/8/4 | 2.1928 $\pm$ 0.0051 | 2.1945 $\pm$ 0.0036 | 2.3810 $\pm$ 0.0039 | 2.3562 $\pm$ 0.0132 |
| 100,000,064 | 740/4124/12/4 | 2.1988 $\pm$ 0.0109 | 2.1991 $\pm$ 0.0139 | 2.3351 $\pm$ 0.0106 | 2.6851 $\pm$ 0.0193 |

**ShiftAdamW validation surface. Each column follows the same set of training trajectories to its named byte budget. Entries are seed means in nats per byte.**

| Parameters | 131,072 bytes | 262,144 bytes | 524,288 bytes | 1,048,576 bytes |
| --- | --- | --- | --- | --- |
| 25,056 | 3.0022 | 2.7533 | 2.5899 | 2.4873 |
| 100,064 | 2.9648 | 2.7149 | 2.5457 | 2.3866 |
| 399,988 | 2.9516 | 2.6834 | 2.5019 | 2.3323 |
| 1,599,984 | 2.9152 | 2.6113 | 2.4128 | 2.2410 |
| 6,400,112 | 2.7899 | 2.5592 | 2.4062 | 2.2301 |
| 24,999,072 | 2.8114 | 2.5593 | 2.3976 | 2.1945 |
| 100,000,064 | 2.8123 | 2.5715 | 2.4087 | 2.1991 |

Figure 1. Final-budget seed means by parameter count. Signed4 uses 524,288 bytes in Campaign I. The other three curves use 1,048,576 bytes in Campaign II. The two EML optimizer curves nearly coincide and both turn upward at the last rung. The vertical gap between campaigns includes the change in token budget.

```text
Parameters        Signed4     LogMuP IEEE     LogMuP Shift     Dense MuP
     25,056       2.6986       2.4873       2.4873       2.5999
    100,064       2.7114       2.3873       2.3866       2.4883
    399,988       2.7112       2.3400       2.3323       2.4246
  1,599,984       2.7527       2.2395       2.2410       2.4280
  6,400,112       2.8126       2.2204       2.2301       2.4277
 24,999,072       2.8858       2.1928       2.1945       2.3810
100,000,064       3.0658       2.1988       2.1991       2.3351
```

```text
NLL    Signed4=S   IEEE=I   Shift=H   Dense=D   overlap=*
3.1         .      .      .      .      .      .      S
3.0         .      .      .      .      .      .      .
2.9         .      .      .      .      .      S      .
2.8         .      .      .      S      S      .      .
2.7         S      S      S      .      .      .      .
2.6         D      .      .      .      .      .      .
2.5         *      D      .      .      .      .      .
2.4         .      *      D      D      D      D      .
2.3         .      .      *      .      .      .      D
2.2         .      .      .      *      *      *      *
          25K   100K   400K   1.6M   6.4M    25M   100M
                           Parameters
```

Figure 1 shows why the penultimate and final rungs must be distinguished. The surface makes the dependence on tokens visible. At each model size, later checkpoints have lower mean validation loss. The gap between adjacent sizes is more irregular. At the largest token budget the penultimate size slightly outperforms the final size on average. Improving the fitted parameter exponent therefore does not require every seed mean to fall at every step. The flattening from roughly 25M to 100M parameters at 1,048,576 bytes is consistent with data limitation. A longer training trajectory would be needed to distinguish this explanation from other large-width optimization effects.

### Estimand, fit and conditional prediction

Following the additive parameter-and-data ansatz of Hoffmann et al., we fit validation loss in natural units to the total parameter count $N$ and the number of consumed bytes $D$. Each architecture has its own coefficients. At fixed $D$ the data-dependent term is absorbed into an effective floor. This changes the meaning of the fitted intercept. [hoffmann](#ref-hoffmann)

$$
L(N,D)=L_\infty+A N^{-\alpha}+B D^{-\beta}.
$$

Nonlinear least squares operates on normalized sizes and budgets, then transforms amplitudes back to the original units. The solver enforces nonnegative amplitudes and exponents and checks the rank of the fitted Jacobian. Flat or increasing parameter curves can leave a floor and an exponent weakly identified. A small residual by itself would then be misleading. The held-out-size calculation refits after removing every observation at the largest size and predicts that size from the remaining ladder. This measures extrapolation by one rung with familiar token budgets. It differs from predicting an unseen corpus or a much longer training run.

**Loss-law parameters. Final-budget fits use only 1,048,576 bytes. Holdout RMSE is in nats per byte after withholding the largest size. Joint RMSE spans all budgets.**

| Model | Fit | $L_\infty$ | $A$ | $\alpha$ | $B$ | $\beta$ | $R^2$ | Holdout RMSE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| IEEE | Final budget | 2.1419 | 4.6818 | 0.2562 | -- | -- | 0.9591 | 0.0376 |
| IEEE | Joint | 1.4796 | 1.9563 | 0.1853 | 45.3345 | 0.3046 | 0.9766 | 0.0733 |
| Shift | Final budget | 2.1500 | 5.0489 | 0.2662 | -- | -- | 0.9710 | 0.0306 |
| Shift | Joint | 1.5529 | 2.0328 | 0.1890 | 59.1996 | 0.3322 | 0.9814 | 0.0584 |
| Dense | Final budget | 2.3523 | 7.0383 | 0.3342 | -- | -- | 0.8988 | 0.0668 |
| Dense | Joint | 1.9398 | 4.0022 | 0.2700 | 1030.2533 | 0.5679 | 0.9866 | 0.1047 |

**Wild-cluster percentile intervals at 95 percent. Each fit has 500 successful replicates. Fixed-budget floors include the data contribution.**

| Model | Fit | $L_\infty$ interval | $\alpha$ interval | $\beta$ interval |
| --- | --- | --- | --- | --- |
| IEEE | Final budget | [2.073, 2.178] | [0.173, 0.353] | -- |
| IEEE | Joint | [1.134, 1.657] | [0.081, 0.294] | [0.221, 0.390] |
| Shift | Final budget | [2.101, 2.178] | [0.196, 0.338] | -- |
| Shift | Joint | [1.267, 1.729] | [0.106, 0.282] | [0.253, 0.416] |
| Dense | Final budget | [2.296, 2.383] | [0.202, 0.489] | -- |
| Dense | Joint | [1.731, 2.020] | [0.097, 0.484] | [0.524, 0.614] |

The wild bootstrap draws a residual sign for each size-and-seed trajectory and applies it to all its checkpoints. It keeps the fitted curve fixed when constructing a synthetic response, then refits to that response. Residuals may be correlated across checkpoints of a trajectory. The construction preserves their co-movement. Its uncertainty remains conditional on this corpus, ladder, optimization recipe and finite collection of seeds. The dense control also fits an additive law well. Goodness of fit and superiority at a matched budget are separate quantities.

The optimizer test resamples whole seeds jointly for IEEE and Shift, preserving every matched size and token budget. The joint parameter exponent difference, Shift minus IEEE, is +0.00371. The 95 percent paired interval [-0.0195, +0.0349] is contained in the equivalence interval defined by an absolute margin of 0.05. Shift has lower loss in 47 of 84 comparisons. This last count describes the paired data. It cannot be treated as independent coin flips because later checkpoints share weights with earlier ones. The exponent result supports replacing the optimizer for this particular grid and estimand.

### Control sensitivity and sealed evaluation

CA-CLAUDE-B3-1 concerns the dense learning-rate schedule. The Campaign II dense hidden rate scales as $32/d$ times the base rate $2^{-9}$ and stabilizes the large endpoint. LogMuP beats this dense recipe in 84 of 84 matched checkpoints. The audit reran the fixed $2^{-10}$ dense recipe at the final token budget. On seed 7 its midrange dense losses were 2.053 and 2.013 nats at the sizes near 1.6M and 6.4M. These were lower than the corresponding LogMuP losses. Changing learning rate and initialization changes the comparison even at equal parameter count. A claim of best-per-parameter architecture performance would require an independently tuned control.

**Sealed-split spot checks from the archived verification. Each row describes one checkpoint. Differences are test minus validation in nats per byte.**

| Parameters | Bytes trained | Seed | Validation | Sealed test | Difference |
| --- | --- | --- | --- | --- | --- |
| 25,056 | 262,144 | 7 | 2.7474 | 2.7834 | 0.0360 |
| 100,064 | 262,144 | 7 | 2.7031 | 2.7850 | 0.0819 |
| 399,988 | 262,144 | 7 | 2.6762 | 2.7643 | 0.0882 |

The sealed records provide a separate check on how validation transfers to untouched bytes. All listed differences are positive. Their magnitudes should be interpreted against the sampling of documents and windows, as well as against seed variability. The largest fitted trajectories are absent from this spot check. Using these rows as a sealed estimate of the largest-size exponent would thus replace the intended population with a different one.

## Wavefront inference and the precision cliff

Compiling an EML expression to a dependency graph makes register lifetime and read-after-write distance explicit. A gate consumes two slots and retires one result. A deeply pipelined exponential/logarithm cell would otherwise wait for a dependent gate. In the barrel schedule each issue slot belongs to a different context running the same program. The program store broadcasts the opcode and slot addresses. Each context maintains its own state. The issue rate can remain high when successive gates of one context have a long dependence chain.

The champion_v2_afi design interleaves 24 contexts. Its operand-read to writeback distance is 17 edges. Reading alternating context parities maps reads and writes onto opposite banks. An UltraRAM configured for NO_CHANGE retains its read output while writing. The scheduling invariant makes that held output harmless. A single additional register in the wrong path changes writeback parity and can invalidate the banking argument despite improving setup slack. Splitting the path while preserving odd latency and keeping the context recurrence longer than the writeback distance addresses both hazards.

The width of the program memory poses a different constraint from the arithmetic lane. Sharing a program across more lanes amortizes storage, but deep block-RAM cascades introduce a fast-corner hold path. Banking the program in UltraRAM, registering its bank selector and using a distinct read/write enable improve the physical implementation without changing the order of retired gates. Adjacent lanes can also share dual-port log and exponential tables. These sharing assumptions are part of the projected whole-device density. The calibrated binary32 estimate is 318 lanes and 79.5 G-EML/s at the design frequency.

### A fixture-specific mantissa threshold

Consider the producer of a downstream log argument $z=a-b$ with $a=\exp(x)$ and $b=\ln y$. For relative perturbations bounded by $u$ on each operand, the absolute perturbation in the difference can approach $u(|a|+|b|)$. The relative amplification factor is therefore

$$
\kappa_{\rm sub}=\frac{|a|+|b|}{|a-b|}.
$$

In the 60-digit reference for the rtx_spheres5 fixture the maximum reported producer condition number is 7.28e+09. Its base-two logarithm is 32.8 bits. Near this cancellation the sign, rather than the magnitude of an aggregate error, determines whether the consumer can execute. In an ideal nearest-rounded format with 32 explicit fraction bits, 2 spurious traps remain on the reference ray. The first trap-free precision in the recorded sweep is 33 explicit bits. This is the mantissa threshold for these inputs and rounding semantics. A condition number explains sensitivity, but alone does not establish a minimum number of fraction bits for every possible implementation or ray.

The trapfree45 design uses a sign bit, eight exponent bits and 36 fraction bits. Internal guard precision protects the subtraction. A native UltraRAM word accommodates the wider slot with zero additional UltraRAM relative to the narrower bank. On 48 fixture vectors the simulator records 0 Gate-0 traps for the 18,346-gate program. A Ray Tracing workload name here denotes an arithmetic DAG with downstream domain checks. Performance units count EML gates evaluated per second, without translating them into rendered frames.

The RTX 4090 reference gives 2.987 G-EML/s in fp64. Its nominal double-to-single arithmetic throughput ratio of 1:64 makes widening an expensive fallback, although the end-to-end gate throughput also reflects special functions and issue dependencies. A custom fraction width avoids switching the whole computation to double. At the target clock, the calibrated wide-lane estimate is 37.5 G-EML/s, or 12.55 times the measured GPU reference. Keeping the raw Yosys LUT density instead gives 16.5 G-EML/s. The difference between those projections is the assumed transfer of a placement-and-packing factor from binary32 to a wider arithmetic circuit.

## Routed clusters and the formal boundary

**Vivado 2025.2 post-route utilization on xcvu47p-fsvh2892-2L-e. Equiv. 18K counts two units per RAMB36. DSP denotes DSP48E2.**

| Top | Lanes | DSP | LUT | FF | RAMB36 | RAMB18 | Equiv. 18K | URAM |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| axi_neon_n16 | 16 | 0 | 26987 | 4234 | 57 | 32 | 146 | 0 |
| champion_n4 | 4 | 0 | 6999 | 4109 | 62 | 24 | 148 | 0 |
| champion_n16 | 16 | 0 | 27086 | 15662 | 206 | 96 | 508 | 0 |
| claude_lns_1c | 1 | 0 | 4877 | 4897 | 34 | 24 | 92 | 0 |

**Timing and vectorless power for the same out-of-context routes at the 250 MHz target. WNS and WHS denote worst setup and hold slack.**

| Top | MHz | WNS (ns) | WHS (ns) | Hold fails | Dynamic W | Total W |
| --- | --- | --- | --- | --- | --- | --- |
| axi_neon_n16 | 159.57 | -2.267 | +0.019 | 0 | 0.901 | 4.193 |
| champion_n4 | 257.60 | +0.118 | -0.022 | 9 | 0.757 | 4.046 |
| champion_n16 | 237.98 | -0.202 | -0.022 | 9 | 2.961 | 6.299 |
| claude_lns_1c | 307.60 | +0.749 | +0.015 | 0 | 0.431 | 3.712 |

The local EDA sign-off delegates a distinct structural check to Yosys. After hierarchy selection and process lowering, `select -assert-none t:$mul` passes for `eml_fused_signed4_lane`, `ARCH_CHAMPION_V2_TRAPFREE45`, `eml_f2_champion_axi_top` and `eml_hbm2_b1_b2_trainer_top`. In the v2 shell's E7 replay drain scanner, the packed flag and PC slices once used the dynamic offsets `scan_ctx*3` and `scan_ctx*15`. The repaired `champion_cluster_slr.v` forms the first index by doubling the context and adding it back. It forms the second by shifting the context left four places and subtracting the original context. Both expressions use zero extension before the shift. The audit therefore covers indexing logic as well as numerical datapaths before technology mapping can decompose a multiply into LUTs.

The route table reports small implemented builds from the vendor tool. Effective frequency follows from target period minus worst setup slack. A positive setup margin can coexist with a failing hold check. The smaller champion meets setup and fails hold. The larger champion fails both checks. In the wider champion build the interpolation path is also setup-critical. The AXI-wrapped design and the signed-log core have different arithmetic and control paths. Their frequencies should be compared together with the work retired per cycle and the numerical contract. A subsequent VU47P implementation reports 250 MHz for one fused exponential lane and 254.07 MHz for a separate general processor with three clusters of four lanes. These are post-route timing estimates. The sixteen-lane Champion in the table executes general EML instructions. Its lane count does not describe the Qwen experiment.

The hold endpoints in the champion program ROM lie on a block-RAM cascade. Reducing arithmetic depth would not repair this path. Conversely, moving the program store does not shorten the interpolation critical path. The post-route blueprint assigns these fixes to different structures. This distinction is consequential when projecting density from LUTs. Slot storage, program memory and table port sharing may bind before logic fabric, while inter-region wiring can reduce the clock of a fully replicated cluster. Whole-die lane rates in the preceding section assume both feasible placement and sufficient independent contexts.

Vectorless dynamic and total watts in the route table are tool estimates for the routed logic and its modeled operating point. The totals include device static power. Replicating a complete total for every lane would repeatedly charge the same static component. A wall-plug calculation also needs shell logic, HBM, PCIe, board conversion losses, operating temperature and actual activity. No conversion of the OOC watts into measured card energy follows from the placement report.

A guard is a different verification target from a placed design. SymbiYosys with Z3 proves by temporal induction that, for a valid issue, the zero flag or negative sign of the log operand produces the specified trap and tag at retirement. The input word widths span $2^{62}$ possible pairs. The overflow protection saturates the exponential path and prevents sign wrap. Reachability covers and deliberate changes to the zero predicate, threshold and saturation behavior exercise the properties. A tagged trap faithfully reporting a rounded nonpositive operand is compatible with a spurious trap relative to the mathematical real result. This explains how the guard proof and the mantissa threshold coexist.

The constant-coefficient exponential and log shift trees have a separate finite check. Across their in-range domains 454,500,785 input values were enumerated with zero reported mismatches. The direct SMT exactness attempt reached its time limit. The evidence for arithmetic equivalence of those trees is exhaustive simulation, whereas the evidence for the temporal guard is induction. Neither result alone establishes instruction ordering, host interaction, or the sign of a real-valued result after a long program.

## Reverse-mode training and HBM scheduling

Figure 2 locates the arithmetic, state storage and communication paths used in the training study. For $z=\mathrm{eml}(x,y)$ and an incoming adjoint $g$, reverse mode adds $g e^x$ to the adjoint of $x$ and $-g/y$ to that of $y$. A log-domain magnitude turns the product or quotient into an addition or subtraction, with sign handled separately. Reverse evaluation therefore needs a forward tape or a way to reconstruct operands. It also needs a correct accumulation policy when several edges address one slot. Forward issue throughput alone gives no bound on reverse execution time.

Figure 2. Wavefront arithmetic and HBM2 training components. The atomic barrel and the fused term lane are alternative arithmetic schedules. The lower panels show the streamer and the cross-region communication scheme. Arrows describe data movement at interfaces. The components have separate synthesis and simulation evidence.

```mermaid
flowchart TB
  subgraph G0["Atomic inference lane"]
    direction LR
    n00["24 contexts<br/>URAM288 NO_CHANGE"]
    n01["Current parity bank<br/>operand read"]
    n00 --> n01
    n02["Dual-port shared<br/>log / exp ROMs"]
    n01 --> n02
    n03["Sibling bank writeback<br/>odd D = 17"]
    n02 --> n03
  end
  subgraph G1["Fused arithmetic lane"]
    direction LR
    n10["Mode-2 input<br/>signed term issue"]
    n11["Exponential lookup<br/>one term / enabled clock"]
    n10 --> n11
    n12["Signed reduction<br/>wide accumulator"]
    n11 --> n12
  end
  subgraph G2["HBM2 training data movement"]
    direction LR
    n20["HBM2 AXI4"]
    n21["8-ARID streamer<br/>out-of-order reads"]
    n20 --> n21
    n22["Ping-pong banks<br/>fill / compute"]
    n21 --> n22
  end
  subgraph G3["Broadcast and reduction"]
    direction LR
    n30["SLR0<br/>memory anchor"]
    n31["SLR1<br/>local tile"]
    n30 <--> n31
    n32["SLR2<br/>local tile"]
    n31 <--> n32
  end
  n22 --> n30
  n32 -.- note["Laguna SLL links; DSP48E2 = 0"]
```

B1-A stores tape state for signed-LNS training and applies its shift-based update after the adjoint reduction. Effective forward/backward CPI on the test program is 1.0039. The ECP5-85F implementation routes at 70.42 MHz. The training scoreboard agrees on 5,120 of 5,120 words. Against the floating reference, the maximum normwise relative gradient error is 2.01e-06. The scoreboard and floating comparison use different reference semantics. If the two operands name the same slot, the outgoing adjoints must both contribute there. The repaired collision case is an important test because ordinary disjoint operands can hide a lost contribution.

B1-B keeps binary32 state in a 24-context barrel and revisits the graph in reverse. Its trace agrees on 103,168 of 103,168 words and its fixture loss drops by a factor of 22.11. The barrel hides pipeline latency across independent contexts during both sweeps. Reduction across contexts and optimizer service still consume cycles between training steps. Retiring one gate each cycle in a long sweep cannot by itself establish one completed weight update per cycle over an entire step.

B1 fused-LSE replaces an expanded Signed4 subgraph with a streaming lane. The interface accepts a term on each enabled clock. Forward execution needs a reference maximum and an exponential sum; reverse execution reuses the normalized information. The fixture consumes 212,992 clocks excluding reset. Relative to its atomic-equivalent gate count the clock ratio is 42.46. The mapped lane uses 2,203 LUTs, 0 DSP48E2 and 0 ECP5 multipliers. This comparison counts the complete simulated fused fixture against the specified atomic proxy. It does not imply the same reduction in elapsed training time at equal physical frequency.

A resource-efficient accumulator must survive both well-separated and equal inputs. When all terms equal the reference maximum, each contributes its full normalized value. A sum sized for a typical random vector can wrap precisely on this simple input. The repaired lane widens the sum and normalization path and supplies a stall input that freezes the transaction coherently. A throughput estimate based on active issue cycles must separately account for stalls, finalization and draining before a new reduction.

### Transactions, fences and the cross-region ring

B2-A alternates compute and DMA buffers in UltraRAM. It can maintain 8 outstanding AXI read IDs. Out-of-order completion makes return order insufficient to identify a destination. The controller uses the ID and a per-burst position to place each beat into the reserved tile. A command may finish issuing its writes before the memory system acknowledges them. An operation that rereads those locations must wait for the relevant write responses. Reusing the staging buffer after its data have been accepted and declaring the memory image durable are different events.

The training-step subset contains 1,023,810 combined read and write beats with 0 crossings of a 4 KiB AXI burst boundary. The separate unfenced overlap sweep excludes initial warmup. With independent channels and two compute cycles per beat, measured read utilization is 99.976%, which rounds to 99.98%. Under shared read/write service the optimizer fixture reaches 99.988% at four cycles per beat. These values depend on the test slave's latency and stalls. High overlap in compute-heavy tiles establishes latency hiding under those conditions. It does not measure peak HBM throughput on a card.

B2-B anchors the memory interface in one region and broadcasts tiles along a 3-SLR ring. Local accumulation and return of reduced data replace the need for every tile consumer to connect directly to the HBM controller. The busiest logical boundary uses 647 Laguna crossing wires, 2.81 percent of its stated budget before placement. The recorded ring test verifies 12,288 optimizer words, and the separate repaired multi-tile test agrees on 18,432 of 18,432 words. The write channel must tolerate data and address handshakes in either order. A master that waits for the address handshake before asserting data valid can deadlock against a subordinate waiting for data. Checking the two channels independently exposed that failure.

The integrated trainer executes 16 steps over 2 memory-resident tiles. A forward descriptor spills a boundary activation. A later reverse descriptor reads that boundary, rematerializes local values, and writes an adjoint. The optimizer reads persistent weights and moments and commits a new memory image. The checker compares 262,144 words per step, including addresses that should retain old contents. Only 608 words per step are written. There are 0 mismatches and the loss falls by a factor of 16.65 on the positive-domain chain fixture. An unchanged sentinel can detect a stray write as effectively as a changed parameter can detect a missing one.

## End-to-end energy, time and cost

The platform comparison joins each architecture's best final-budget, largest-size validation checkpoint to the timing or counter record with the same seed. Hence the numerical loss is inherited from the GPU trajectory when assigned to a hardware scenario. The two CUDA rows use the actual selected run; averaging seconds over heterogeneous devices while retaining energy and loss from one run would produce an inconsistent observation. The comparison is per training run at a fixed token budget. It does not match platforms by time to an identical target loss.

**Largest-size, final-budget trajectories. CUDA seconds are measured, CUDA joules use 0.65 times device TDP, and all USD entries use assumed hourly rates. F2 and ASIC seconds and joules are modeled.**

| Execution and grade | Seed | NLL | Seconds | Joules | USD |
| --- | --- | --- | --- | --- | --- |
| CUDA dense (timed) | 7 | 2.3207 | 26.79 | 7,837 | 0.00781 |
| CUDA EML (timed) | 59 | 2.1844 | 102.09 | 19,908 | 0.02978 |
| F2 atomic (model) | 31 | 2.1870 | 245,568.21 | 21,317,402 | 112.55210 |
| F2 fused (model) | 31 | 2.1870 | 4,780.81 | 449,750 | 2.19121 |
| ASIC fused (model) | 31 | 2.1870 | 17.37 | 1,604 | 0.00217 |

The selected GPU EML trajectory ran on the A6000. Across the seeds at this endpoint, the mean elapsed time was 61.43 seconds. For atomic F2, the Track B narrative gives 162,155 seconds. Both the detailed calibration and the stored cost frontier yield 245,568.21 seconds for this row. We use the counter-derived value throughout.

The F2 atomic case amortizes a corrected forward census of 123 gates per signed weight pair over 318 lanes. Fused execution uses a 364-lane target. It counts projection terms, causal attention, auxiliary reductions and optimizer work. The reverse schedule assumes cached inputs allow one clock of reverse work per forward core term. Memory traffic is borrowed from a rematerializing training schedule, and a bandwidth term is added to the FPGA compute time. This is conservative with respect to overlap at that bandwidth. It could still underestimate traffic if cache residence or available bandwidth falls short.

CA-CLAUDE-B3-2 through CA-CLAUDE-B3-4 concern where these constants originate and which work was counted. The standalone Mode-2 sinh synthesis establishes DSP48E2 count 0. The lane count, frequency and energy per term used in the fused projection come from Signed4 resources and a separate routed lane calibration. There is no timed, power-characterized integrated Mode-2 backward trainer in this evidence. The atomic model now charges for the expanded signed weight pair; its attention and reverse contributions also involve assumptions. A FLOP, an atomic gate and a fused exponential term each represent different work. Equal nominal operation budgets cannot be substituted across these cases.

In the ASIC scenario a 7 nm array of 16,384 fused lanes runs at 1.5 GHz. Dynamic energy is charged at 3.0 pJ per counted term plus 3.9 pJ per transferred byte, with static power integrated over predicted time. Relative to the selected dense GPU trajectory, the modeled energy ratio is 4.9 and the modeled cost ratio is 3.6, both in favor of the ASIC. The dense GPU energy already contains a utilization assumption. The ASIC hourly charge is a scenario price, not a measured silicon production or service cost. These are conditional comparisons between two energy models and two pricing assumptions, even though one elapsed time comes from a real GPU.

The principal uncertainty is the denominator of sustained throughput. A deeper pipeline can preserve issue interval but increase the number of interleaved contexts, the size of saved state and traffic between phases. An unhidden gradient scatter costs more than a single forward term. Slower arithmetic can partially hide memory latency; faster arithmetic can expose it. Moving from FPGA to ASIC thus changes both the arithmetic rate and the fraction of memory traffic that can be hidden. A board-level Mode-2 trace, timing closure and activity-based power for the integrated workload would directly narrow these uncertainties.

## Pretrained inference and the limits of fixed-point transfer

### Separating the learned function from its arithmetic

The scaling campaigns changed how a model represents a function. We therefore tested a second question. How closely does a different evaluation of a fixed function reproduce its outputs? The earlier hyperbolic attention map replaces each projected coordinate by $2\sinh(\tanh(x/2))$ and rounds the scale to a power of two. On a width-four example with query $q=(1,0,0,0)$, keys $(3q,0)$, values $(q,0)$ and zero bias, the scales coincide. The coordinate transform alone reduces the first output by 14.6%. Using the raw projections and exact inverse square root recovers the reference on this example.

In a separate matched byte-model experiment, three paired initializations shared data order and optimizer settings. The two evaluation paths agreed at all 16,704 primary prediction positions. Neither solved both members of any of the 2,208 primary premise-swap pairs. Agreement can preserve a failure. An atomic replay using trained weights checked intermediate activations and two logits on one two-byte input. Its 859,008 gates used a finite Gaussian activation series and gave a maximum absolute discrepancy of 8.88e-16 against double precision.

### One checkpoint and two behavioral tests

We loaded the same 494,032,768 parameters of Qwen2.5-0.5B-Instruct [qwencheckpoint](#ref-qwencheckpoint) into an eager Transformers reference, a dense double-precision implementation and a signed-log implementation. For nonzero factors the last path computes $|xy|=\exp(\ln|x|+\ln|y|)$ and restores the sign separately. Zero terms underflow to zero by construction. The CPU implementation uses ordinary reductions, sign logic and rotary coefficients across all 24 layers. A separate 1,832-gate atomic circuit checked four-coordinate examples of RMSNorm, rotary position encoding and the SwiGLU gate. Only these isolated primitives were lowered to atomic gates in the Qwen experiment.

We packed 514 prompt tokens into 224 prefix nodes with attention restricted to ancestors and self. The eager reference processed each prompt separately. All three paths chose the same first token on 16 prompts. The expected digit appeared first in 10 cases. Changing one premise changed the expected answer in each pair. Both predictions were correct in 4 of 8 pairs. First-token scoring can penalize a correct answer preceded by an explanation.

On 4 further prompts, the eager model generated greedily with a key-value cache. Both other paths independently scored every reference prefix. Agreement at all 28 decisions through termination implies the same greedy continuations by induction. Only 2 answers exactly matched the requested numeral. One response correctly evaluated an expression but included its working. Another returned 12 for three bags of six after giving away four. These probes measure behavioral preservation on selected inputs. They cannot establish general reasoning or sampling equivalence.

Across both tests, the largest absolute logit discrepancy was 9.40e-13 between dense and signed-log implementations and 2.80e-05 between signed-log and the eager reference. The reference uses single precision internally for normalization and softmax. The primary dense and signed-log CPU passes took 1.74 and 106.52 seconds. The latter included instrumentation and overlapped another job. These timings describe the software runs only.

### Where the word format fails

**Unscaled magnitudes on the primary batch. The last column counts projections or layer-head combinations with a product magnitude at least 128. For other operations it flags whether the peak crosses that threshold. Live pairs exclude masked positions.**

| Quantity | Peak magnitude | Above range |
| --- | --- | --- |
| Projection products | 1,081.33 | 3/169 |
| Query-key, all | 6,805.40 | 84/336 |
| Query-key, live | 6,755.62 | 79/336 |
| Probability-value | 9.92 | 0/336 |
| RoPE products | 219.53 | yes |
| SwiGLU output | 1,817.01 | yes |
| Raw attention sum | 13,914.22 | yes |
| RMSNorm sum of squares | 3,004,807.19 | yes |

For each projection we selected 64 random products and the product of greatest magnitude. A single simulated Mode-2 lane evaluated the exponential terms of 10,985 products. Signs, logarithms and rescaling remained in software. All 3 clipped terms were deliberately selected peaks in feed-forward down projections. The relative Euclidean error over this peak-enriched sample was 0.85. This sample cannot estimate the population frequency of clipping.

Power-of-two shifts of 4, 4, 5 bits on the affected projections eliminated sample saturation. The maximum absolute error fell to 6.30e-05, with relative Euclidean error 4.91e-08. Rescaling rounded 1 nonzero term to zero. The same batch determined and tested these shifts. Generalization to unseen prompts remains unmeasured.

A separate dense replay measured attention and intermediate ranges. The implementation computes dot products before applying the mask, so its largest term can come from unrelated branches of the prefix tree. Even after excluding those pairs, 79 heads exceeded the term limit. The RMSNorm sum covers all normalization inputs, including the final normalization. Its magnitude illustrates the need for separate accumulator widths. The table compares each peak with the same hypothetical Q8.24 limit. Only the sampled projection exponentials went through RTL.

The packed batch issued 84.49 billion matrix-product terms. Counting each input and output once per matrix call gives 5.38 GB in double precision before scratch storage. Cache reuse determines physical traffic. The routed general-purpose clusters and the single simulated exponential lane execute different operations. Neither supplies a measured full-model inference rate or energy cost.

## Discussion and conclusion

Across these experiments, the same operator induces two different width problems. The outer logarithm drives stochastic gradients toward a diffuse simplex as the model grows. The final subtraction consumes significand bits as a program approaches a domain boundary. One problem calls for an architectural change to how learned features enter a loss. The other calls for a precision choice conditioned on downstream consumers. A hardware design that handles only the worst relative error of an isolated exponential can miss both.

The evidence supports a positive parameter-and-token scaling fit on a byte corpus and a paired equivalence result for the hardware optimizer. It also identifies realizable pieces of a multiplier-free training system. The training path still requires a full-size, numerically validated Mode-2 training execution at a measured board power. Remaining experimental questions include whether the final-budget plateau moves with additional training bytes, how an independently LR-tuned dense model compares along the whole ladder, and whether the same conclusions hold for other corpora and context lengths. The supplied operation counts make prospective hardware performance testable without treating a projection as a completed experiment.

### Priority experiments for inference

The most informative next experiment is a complete fixed-point block. Start with the down projection in zero-based layer 21, which produced the largest projection term, and separately test the head with the largest live attention product. Choose scaling rules on calibration data, freeze them, then replay unseen prompts. Scaling an RMSNorm input by $2^{-s}$ requires scaling its epsilon by $2^{-2s}$. Test the representability of both quantities and the width of the accumulator.

First compare RTL and integer outputs bit for bit. Insert the block into the dense model and report saturation, terms rounded to zero, logit error, the margin between the two highest logits and changed greedy choices. Repeat through the full network to expose accumulated error. If these tests pass, compare one, four and sixteen fused lanes under identical memory constraints. Count stalls and useful terms per cycle before increasing parallelism.

A physical comparison should hold weights, prompts, batch size and decoding policy fixed. Time from request to first token with weights resident, then divide the remaining token count by elapsed decode time. Report latency distributions, measured memory traffic and joules per output token alongside answer agreement. A second checkpoint, such as DeepSeek-R1-Distill-Qwen-1.5B, would test portability. Larger expert models additionally require routing and memory measurements. These experiments remain open.

## Appendices

## Mathematical details and reproduction of the fits

To derive the reference-coordinate norm, write $Px=x-x_1\mathbf 1$. The first output coordinate vanishes. Restricted to the other coordinates, $PP^\top$ has block $I+\mathbf 1\mathbf 1^\top$ of size $d-1$. Its largest eigenvalue is $d$, attained for a common perturbation across that block. The remaining nonzero eigenvalues equal one. The resulting $\sqrt d$ operator norm explains why a bounded perturbation in a chosen channel can have a growing aggregate effect. This is a deterministic statement about centering, independent of the statistical assumptions in the variance calculation.

For the hyperbolic edge the weight derivative is the signed forward branch contribution, and the input derivative exchanges a difference for a sum. Explicitly, for $h=e^{w+t}-e^{w-t}$ one has $\partial_w h=h$ and $\partial_t h=e^{w+t}+e^{w-t}$. Both directions can reuse the pair of exponentials if retained. This supplies the algebra behind the cached reverse proposal. A complete schedule must further multiply by incoming adjoints through the appropriate log-domain operation, accumulate across fan-out, backpropagate the squash and handle RAM port conflicts. The identity fixes terms needed at one edge. Its reuse lifetime is a property of the schedule.

Under an assumed budget $C=kND$, substituting $D=C/(kN)$ into the joint fit yields a stationary allocation. With $A,B,\alpha,\beta$ positive and $U=C/k$, the first-order condition balances the marginal loss reduction obtained by spending on each variable.

$$
N_* = \left(\frac{\alpha A}{\beta B}U^\beta\right)^{1/(\alpha+\beta)},\qquad D_*=U/N_*.
$$

The optimum can lie outside the observed rectangle. Its apparent precision can be misleading because the intercept and amplitudes trade off against exponents over a short range, and because the conversion $k$ is hardware dependent. The fitted exponents reported here describe observed loss. A compute-optimal prescription needs a validated cost surface as well. The conditional formula illustrates precisely where the extra assumption enters.

To reproduce the summaries, group the observations by architecture, exact total parameter count and consumed bytes. Compute a seed mean and the population standard deviation within each cell. For optimizer wins, join on size, bytes and seed before comparing losses. Recomputing a fit uses the unaveraged observations. Normalize the independent variables by their minimum observed values, optimize the additive model in loss space, and transform the amplitudes back. Excluding the largest size must occur before estimating any holdout coefficients. The table verifier independently recomputes joint goodness of fit and held-size RMSE from the recorded data and coefficients.

## Architectural contracts and reproducibility

The finite-state guard is synchronous. A comparison between input and output in the same cycle would check the wrong instruction whenever multiple contexts are in flight. The proof delays valid and expected flags to the retirement cycle. Invalid bubbles cannot assert a valid trap. Reset and pipeline fill matter for this statement. The proof covers all encodings presented to that guard, while numerical precision is assessed against a high-precision reference on explicit programs. For CSD, enumerating the legal input domain tests every shift-tree output against the integer reference. Extending any of these guarantees to a modified word width requires revisiting its own domain and comparison rule.

At a memory boundary, verification needs identities as well as counters. A trace with correct numbers of read requests, return beats and final responses can still place data in the wrong tile. The reference executes the descriptor sequence on a private memory image. The implementation sees independent channel stalls and may have several requests in flight. Comparing final memory across written and unwritten addresses catches incorrect ID lookup, aliasing and accidental early release of a buffer. Waiting for the final response before exposing a dependent read is what makes the sequential reference a legitimate oracle.

In the FPGA roofline, let $K$ denote total issued terms or gates, $P$ the lane count, $M$ the number of HBM bytes and $b$ the assumed bytes per fabric cycle. For the archived FPGA scenarios the counters serialize the lane-time and byte-time contributions. In the ASIC scenario the calibration divides compute work by lane count to obtain cycles and charges HBM traffic in energy. Its quoted seconds therefore depend on memory service keeping pace. With frequency $f$, static power $P_s$, per-operation energy $e_o$, and per-byte energy $e_b$, the accounting identities are

$$
T_{\rm FPGA}=\frac{\lceil K/P\rceil+\lceil M/b\rceil}{f},\qquad E=Ke_o+Me_b+P_s T.
$$

Parallelism can hide time without eliminating the corresponding energy. Conversely, increasing a byte count changes both time and energy in the FPGA model, and only the explicit byte energy in the ASIC calculation at a fixed compute schedule. The distinction matters most for a very large array where a high fabric issue rate can imply an unrealistically large required memory bandwidth. At the largest endpoint, the calibration charges 2,885,874,221,056 HBM bytes. Completing that traffic in the projected time would require a mean service rate of 166.2 GB/s, even with no additional transfers from cache misses. The comparison table reports the calibration as supplied and does not convert an unstalled issue count into a bandwidth guarantee.

The artifact manifest identifies the campaign observations, optimizer comparison, per-seed calibration and sealed checks separately from the synthesis, simulation and formal reports. The accompanying verifier reads those records, reconstructs the tables, checks literal cells in both manuscript formats and compares the two renderings to their common claim specifications. A successful check authenticates the transcription and specified arithmetic against the repository snapshot. Replaying GPU training, synthesizing RTL, rebuilding Lean proofs and measuring physical power are distinct reproduction tasks.

### Primary artifact index

- [Naive campaign](../../experiments/eml_lm_scaling/results/b3_campaign1_unscaled_252pts.json)

- [LogMuP campaign and fits](../../experiments/eml_lm_scaling/results_campaign2_logmup/b3_campaign2_logmup_chinchilla_252pts.json)

- [Sealed evaluation](../../experiments/eml_lm_scaling/results_campaign2_logmup/b3_sealed_test_split_verification.json)

- [Independent scaling audit](../../experiments/eml_lm_scaling/debate/r3_claude_independent_b3_audit.json)

- [Platform counters](../../experiments/eml_lm_scaling/results_campaign2_logmup/hardware_calibration_b3_campaign2.json)

- [Routed inference clusters](../../experiments/aws_f2_collated_report.json)

- [Guard and shift trees](../../hardware/eml_fpga/formal/formal_summary.json)

- [End-to-end training scoreboard](../../hardware/eml_training/debate/r3_gpt_b1_b2_integration.json)

- [Evidence grades](../../TRUST_BOUNDARY.md)

- [Pre-mapping audit](../../experiments/aws_f2_results/local_eda_signoff.json)

- [Optimizer RTL](../../hardware/eml_training/b1_gpt_barrel_backward/champion_adamw_unit.v)

- [Attention example](../../docs/research/attention_parity.json)

- [Matched training](../../docs/research/equivalence.json)

- [Pretrained probes](../../docs/research/qwen_equivalence.json)

- [Greedy continuations](../../docs/research/qwen_sequences.json)

- [Arithmetic ranges](../../docs/research/qwen_attention_range.json)

- [Fused and cluster routes](../../experiments/aws_f2_results/vu47p_v2_and_b1_b2_collated_metrics.json)

## References

<a id="ref-derrida"></a> B. Derrida. Random-energy model. Physical Review B. [Article](https://doi.org/10.1103/PhysRevB.24.2613).

<a id="ref-hoffmann"></a> J. Hoffmann et al. Training Compute-Optimal Large Language Models. [Paper](https://arxiv.org/abs/2203.15556).

<a id="ref-yang"></a> G. Yang et al. Tensor Programs V. [Paper](https://arxiv.org/abs/2203.03466).

<a id="ref-adam"></a> I. Loshchilov and F. Hutter. Decoupled Weight Decay Regularization. [Paper](https://arxiv.org/abs/1711.05101).

<a id="ref-lns"></a> J. Zhao et al. LNS-Madam. [Paper](https://arxiv.org/abs/2106.13914).

<a id="ref-finn"></a> Y. Umuroglu et al. FINN. [Paper](https://arxiv.org/abs/1612.07119).

<a id="ref-odrzywolek2026"></a> Andrzej Odrzywołek. All elementary functions from a single binary operator. arXiv:2603.21852v2 (2026). [Source](https://arxiv.org/abs/2603.21852v2).

<a id="ref-kaplan2020"></a> Jared Kaplan, Sam McCandlish, Tom Henighan, Tom B. Brown, Benjamin Chess, Rewon Child, Scott Gray, Alec Radford, Jeffrey Wu, Dario Amodei. Scaling Laws for Neural Language Models. arXiv:2001.08361 (2020). [Source](https://arxiv.org/abs/2001.08361).

<a id="ref-miyashita2016"></a> Daisuke Miyashita, Edward H. Lee, Boris Murmann. Convolutional Neural Networks using Logarithmic Data Representation. arXiv:1603.01025 (2016). [Source](https://arxiv.org/abs/1603.01025).

<a id="ref-bitnet2024"></a> Shuming Ma, Hongyu Wang, Lingxiao Ma, Lei Wang, Wenhui Wang, Shaohan Huang, Li Dong, Ruiping Wang, Jilong Xue, Furu Wei. The Era of 1-bit LLMs: All Large Language Models are in 1.58 Bits. arXiv:2402.17764 (2024). [Source](https://arxiv.org/abs/2402.17764).

<a id="ref-addernet2020"></a> Hanting Chen, Yunhe Wang, Chunjing Xu, Boxin Shi, Chao Xu, Qi Tian, Chang Xu. AdderNet: Do We Really Need Multiplications in Deep Learning?. CVPR, pp. 1468–1477 (2020). [Source](https://openaccess.thecvf.com/content_CVPR_2020/papers/Chen_AdderNet_Do_We_Really_Need_Multiplications_in_Deep_Learning_CVPR_2020_paper.pdf).

<a id="ref-khovanskii1991"></a> Askold G. Khovanskii. Fewnomials. Translations of Mathematical Monographs, vol. 88, American Mathematical Society (1991). [Source](https://doi.org/10.1090/mmono/088).

<a id="ref-qwencheckpoint"></a> Qwen Team. Qwen2.5-0.5B-Instruct. [Model card and pinned weights](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775).
