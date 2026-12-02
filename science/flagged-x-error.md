# Flagged qubit X and the deterministic error scale

The finite sine-battery construction gives half-diamond error $`O(L^{-2})`$ for a deterministic gate. For qubit $`X`$, requiring the **same instrument** to also announce an exact success branch rules out this error scale if the failure probability vanishes. The tradeoff comes from the overlap between the two energy-shifted failure amplitudes. [Deterministic construction](battery_construction.md#6-diamond-distance-from-the-reduced-channel) · [Joint proof and finite certificates, pinned version](https://github.com/GoGoKo699/Heralded-Gate-Battery/blob/5b6628f0db965c05104c1907e15859259f8b49c0/science/qubit-x-tradeoff.md)

## One instrument and two accuracy requirements

Take qubit energies 0 and 1 and a battery with exactly $`L\ge2`$ consecutive levels $`0,\ldots,L-1`$ of the same spacing. The battery may be mixed and begins independently of the qubit and any reference. One unitary conserves total energy on qubit, battery, and a two-state energy-degenerate flag. The battery is the only energy reservoir. The flag yields two completely positive maps $`\Phi_{\mathrm{s}},\Phi_{\mathrm{f}}`$. Define

```math
\mathcal X(\rho)=X\rho X,\qquad
\Phi_{\mathrm{s}}=(1-f)\mathcal X,\qquad
\delta=\tfrac12\|\Phi_{\mathrm{s}}+\Phi_{\mathrm{f}}-\mathcal X\|_{\diamond}.
```

The first map identity means that success is exact even on inputs entangled with a reference, with input-independent probability $`1-f`$. The norm evaluates the channel after the flag is discarded. Write $`M=\lceil L/2\rceil`$, the length of the longer parity chain, and $`\delta_L(f)`$ for the infimum over these implementations at fixed $`f`$.

Every implementation satisfies

```math
f\ge\frac{1}{M},\qquad
\delta\ge\frac{f-\sqrt{f^2-M^{-2}}}{2}
\ge\frac{1}{4M^2 f}.
```

Thus $`f\delta\ge 1/(4M^2)`$. If $`\delta\le K/L^2`$ along a family with fixed $`K`$, then $`f\ge L^2/(4KM^2)`$, which is bounded away from zero. Conversely, if $`f\to0`$ along a feasible sequence, then $`L^2\delta\to\infty`$. This obstructs combining vanishing exact-success failure with the deterministic precision scale on the same finite ladder.

## Why the discarded flag leaves a lower bound

Let $`p_j`$ be the initial battery probability at level $`j`$, extended by zero beyond the ladder. Purify the battery if needed. For $`f<1`$, the success map has a rank-one Choi operator, so the success vector factors as the flipped qubit and a common environment vector independent of the qubit input. Let $`q_j`$ be the squared norm of that vector at battery output level $`j`$. If $`f=1`$, take $`q_j=0`$. Conservation requires

```math
\sum_j q_j=1-f,\qquad
0\le q_j\le\min(p_{j-1},p_{j+1}).
```

A correct flip ending at level $`j`$ can come from qubit 0 with battery $`j+1`$, and qubit 1 with battery $`j-1`$. Their correct-flip failure amplitudes have squared norms bounded by $`p_{j+1}-q_j`$ and $`p_{j-1}-q_j`$. Hence their total overlap is at most

```math
\Gamma_{\mathrm f}
=\sum_{j=0}^{L-1}\sqrt{(p_{j-1}-q_j)(p_{j+1}-q_j)}.
```

The correct-flip failure probabilities for the two basis inputs sum to at most $`2f-p_0-p_{L-1}`$, since the two extreme total-energy sectors cannot flip. Projecting the normalized Bell output onto the ideal flipped Bell state gives success contribution $`1-f`$ and failure contribution at most $`(2f-p_0-p_{L-1}+2\Gamma_{\mathrm f})/4`$. This measurement lower-bounds the half-diamond error by

```math
\delta\ge \frac f2+\frac{p_0+p_{L-1}}4-\frac{\Gamma_{\mathrm f}}2.
```

For the overlap, order the even and odd battery populations on separate paths and add a zero ghost site at each end of both paths. For an edge from populations $`x`$ to $`y`$, let $`q`$ be the intervening success weight, with zero on the ghost edges. Put $`a=(x+y)/2-q`$ and $`d=|x-y|/2`$. Then $`a\ge d`$, $`\sum a=f`$, and $`\sum d\ge1/M`$. The last inequality follows because along each path the total variation from zero up to its maximum and back to zero is at least twice that maximum. The sum of both maxima is at least $`1/M`$ by normalization. Cauchy–Schwarz gives

```math
\Gamma_{\mathrm f}
=\sum\sqrt{(a-d)(a+d)}
\le\sqrt{f^2-(\textstyle\sum d)^2}
\le\sqrt{f^2-M^{-2}}.
```

This proves the stated lower bounds. The common success vector uses part of both shifted amplitudes at each output energy. The overlap of the residual amplitudes determines how much of the original coherence the failure output can retain. [Watrous bridge for instruments and the Bell test](../learning/ANCHOR_BRIDGE.md#flagged-x)

## The sharp ladder comparison

The joint calculation attains the underlying overlap optimization using a reflection-symmetric profile and one battery state coherent within each input parity. The relative channel after composing with the ideal flip is Pauli, so the Bell lower bound equals its half-diamond error. In particular, on the deterministic endpoint where $`f=1`$,

```math
\delta_L(1)=\sin^2\left(\frac{\pi}{L+1}\right)
\sim \frac{\pi^2}{L^2}.
```

At fixed $`c=Lf>2`$ the sharp asymptotic is of order $`L^{-1}`$ on either parity:

```math
\lim_{L\to\infty}L\,\delta_L(c/L)=\frac{c-\sqrt{c^2-4}}2.
```

At $`f=2/L`$ the exact error is $`3/(2L)`$ for both parities. At minimum feasible failure, $`L\delta_L`$ tends to 2 on odd ladders and equals $`3/2`$ on even ladders. The parity dependence occurs in a failure window of width $`L^{-2}`$ around $`2/L`$. [Exact finite frontiers for 5, 7, and 9 levels, asymptotic proof, and verifiers](https://github.com/GoGoKo699/Heralded-Gate-Battery/blob/main/science/qubit-x-tradeoff.md)

The deterministic construction in this repository uses overlap of the full shifted battery packets. Heralded-Gate-Battery supplies the sector constraints for a common exact-success vector. Combining those two conditions on a single instrument replaces the full-packet overlap by $`\Gamma_{\mathrm f}`$ and yields the product bound. [Conserving shifts](battery_construction.md) · [Heralded sector filter](https://github.com/GoGoKo699/Heralded-Gate-Battery/blob/main/science/sector-filter.md)
