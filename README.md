# Quantum Control Coherence

How much coherence must a finite quantum controller contain to implement a gate while conserving total energy exactly?

The **rational rank of the energy transitions used by the gate** determines both how much phase coherence the controller needs and how quickly its minimum dimension grows with accuracy. Each independent active frequency contributes half a bit to the logarithmic coherence requirement for every halving of the allowed error.

## Principal result

Let $`H=\sum_E E\Pi_E`$ be a fixed finite-dimensional Hamiltonian and $`U`$ a fixed target unitary. The controller, called a battery, begins in an arbitrary state $`\beta`$ independent of the unknown system input. A joint unitary $`V`$ obeys exact additive energy conservation, $`[V,H+H_B]=0`$. Define

```math
r_U=\dim_{\mathbb Q}\mathrm{span}_{\mathbb Q}
\{E-F:\Pi_EU\Pi_F\ne0\}.
```

The charged resource is the battery's initial entropic energy coherence,

```math
C(\beta,H_B)=S(\Delta_{H_B}\beta)-S(\beta),
```

where dephasing removes coherence between distinct total battery energies and entropy is measured in bits. Optimize coherence and total battery dimension separately over all finite battery Hamiltonians, mixed states, and conserving interactions. For either reference-assisted worst-case squared-fidelity infidelity $`e=\epsilon_F`$ or half-diamond error $`e=\delta`$, the [resource theorem](science/model.md#4-exact-statement-of-the-resource-law) gives, as $`\varepsilon\downarrow0`$,

```math
\begin{aligned}
C_{\min}^{(e)}(\varepsilon)
&=\frac{r_U}{2}\log_2(1/\varepsilon)+O_{H,U}(1),\\
D_{\min}^{(e)}(\varepsilon)
&=\Theta_{H,U}(\varepsilon^{-r_U/2}).
\end{aligned}
```

For $`r_U=0`$, the gate commutes with the Hamiltonian and a one-dimensional, zero-coherence battery implements it exactly. The constructive family has nonnegative, finite battery energies and achievable mean energy $`O_{H,U}(\varepsilon^{-1/2})`$.

## What the rank changes

The same three-level gate can require different dimension exponents, while an unused level adds no active frequency. Here $`F_3`$ is the qutrit Fourier gate and $`H_2`$ the qubit Hadamard gate.

| System energies | Target gate | Active rank | Minimum dimension |
|---|---|---:|---|
| $`0,1`$ | $`H_2`$ | 1 | $`\Theta(\varepsilon^{-1/2})`$ |
| $`0,1,2`$ | $`F_3`$ | 1 | $`\Theta(\varepsilon^{-1/2})`$ |
| $`0,1,\sqrt2`$ | $`F_3`$ | 2 | $`\Theta(\varepsilon^{-1})`$ |
| $`0,1,\sqrt2`$ | $`H_2\oplus1`$ | 1 | $`\Theta(\varepsilon^{-1/2})`$ |
| Any finite spectrum | $`[H,U]=0`$ | 0 | Exactly 1 |

The [worked examples](science/examples.md) also cover degenerate energies, a finite global-phase stabilizer, small-angle gates, and rational approximants. Exact spectral relations determine the asymptotic rank. The constants and crossover scales need not remain uniform as those relations or the gate change.

## Sister project

For qubit $`X`$ on a resonant ladder of $`L`$ levels, a single instrument with an exact success branch of probability $`1-f`$ and half-diamond error $`\delta`$ after discarding the flag must satisfy $`f\delta\ge 1/(4\lceil L/2\rceil^2)`$. Thus the deterministic $`O(L^{-2})`$ error scale requires failure bounded away from zero. [Deterministic-error note](science/flagged-x-error.md) · [Heralded-Gate-Battery](https://github.com/GoGoKo699/Heralded-Gate-Battery)

## Read the science

Start with the [model and theorem](science/model.md), then follow the proofs or the physical interpretation according to your question.

| Question | Authoritative account |
|---|---|
| What is optimized, and under which accuracy convention? | [Model, assumptions, and resource law](science/model.md) |
| Why can one time parameter contain several active phases? | [Transition rank and the closed gate orbit](science/transition_rank.md) |
| Why must every finite mixed battery carry enough coherence? | [Orbit information, recycling, and the converse](science/coherence_converse.md) |
| How is a finite, globally unitary conserving controller built? | [Energy lattice, boundary completion, and error bounds](science/battery_construction.md) |
| What changes when the same controller must announce exact success? | [Qubit X with an energy-degenerate flag](science/flagged-x-error.md) |
| What happens in concrete systems and limiting cases? | [Examples](science/examples.md) |
| What does the result say about physical resources? | [Interpretation](science/interpretation.md) |
| Which methods and endpoints come from earlier work? | [Related work and proof dependencies](references/RELATED_WORK.md), [BibTeX](references/references.bib) |

The converse reads a single time-translated battery at several resolutions. Shorter prefixes keep the coarse estimates reliable even when the finest estimate is wrong. The remaining uncertainty in the gate label stays bounded, which gives the additive-constant coherence law and the constant-factor dimension law. The [attribution map](references/RELATED_WORK.md#what-is-inherited-and-what-is-established-here) credits the established recycling and unitary-estimation primitives and compares the closest programming result.

## Learn the project

The single educational anchor is **John Watrous, *The Theory of Quantum Information* (Cambridge University Press, 2018)**. The [source bridge](learning/ANCHOR_BRIDGE.md) identifies the relevant sections, translates conventions, and explains the additional orbit, information, and conserving-controller arguments used here. In particular, Watrous's unsquared fidelity must be squared before applying this project's infidelity convention.

Start with the [learning guide](learning/README.md) and the [worked controller tutorial](learning/TUTORIAL.md). The [30-milestone map](learning/MILESTONES.md) provides a common route through the whole contribution: **12 background/preliminaries milestones** assemble the states, channels, conservation, accuracy, and information framework; **18 narrative/innovation milestones** connect the active orbit and converse to the finite construction and the matching resource bounds. Each milestone states a central question, understanding target, earlier dependencies, conceptual connection, and scientific sources.

Use the selected book alongside the project explanations. The specialist proof route remains available above, and [llms.txt](llms.txt) maps both scientific and learning questions to their authoritative files.

## Reproduce the finite construction

From the repository root:

```bash
python -m pip install -r verification/requirements.txt
python verification/verify_construction.py
python verification/verify_converse.py
```

The [verification suite](verification/README.md) compares a directly assembled finite energy-block unitary with an independently evaluated overlap-kernel channel. It exercises eight models and 24 global unitaries, with exact integer energy-conservation checks. The [recorded output](verification/results.json) reports zero conservation violations, a maximum channel discrepancy of $`2.22\times10^{-16}`$, and a maximum unitarity entry defect of $`4.44\times10^{-16}`$.

The construction checks include spectators, degenerate energies, coincident total-energy sectors, and the rank-zero case. They test the construction and its finite bounds. The converse check exercises local gate geometry and decodes correlated coarse-to-fine failures. The analytic proofs establish the general resource law; sampled fidelities and scaling data are not substitutes for its converse or an exact diamond-norm optimization.

## Scope

The system, gate, and exact spectrum remain fixed as the error tends to zero. The theorem charges initial coherence and total battery dimension. It does not impose a return condition, bounded interaction time, locality, efficient preparation, or a fixed battery architecture. Its mean-energy statement concerns the explicit upper-bound construction. Approximate conservation and simultaneous growing-system limits require separate analysis.

For question-based navigation and retrieval, see [llms.txt](llms.txt).

## Purpose

This repository serves as a record of the work and a guide for the author’s self-directed learning. For discussion or potential collaboration, please contact Ruge Lin at [gogoko699@gmail.com](mailto:gogoko699@gmail.com).
