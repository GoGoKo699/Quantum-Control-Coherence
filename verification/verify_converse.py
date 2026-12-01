#!/usr/bin/env python3
"""Check local orbit geometry and correlated errors in the multiscale decoder."""

from __future__ import annotations

import argparse
from itertools import product
import json
import math
from pathlib import Path
import platform

import numpy as np

from verify_construction import Case, cases, require


TOL = 1e-12


def gate(case: Case, phase: np.ndarray) -> np.ndarray:
    coordinate_phases = np.exp(-1j * (np.asarray(case.shifts) @ phase))
    return coordinate_phases[:, None] * case.target * coordinate_phases.conj()


def overlap(case: Case, phase: np.ndarray) -> complex:
    return np.vdot(case.target, gate(case, phase)) / case.d


def analytic_overlap(case: Case, phase: np.ndarray) -> float:
    first = phase[0]
    if case.name == "qubit_hadamard":
        return float(np.cos(first / 2) ** 2)
    if case.name == "qutrit_spectator":
        return float((1 + 2 * np.cos(first / 2) ** 2) / 3)
    second = phase[1]
    return float(abs(1 + np.exp(-1j * first) + np.exp(-1j * second)) ** 2 / 9)


def verify_geometry(case: Case, expected_covariance: np.ndarray) -> dict:
    shifts = np.asarray(case.shifts)
    differences = (shifts[:, None, :] - shifts[None, :, :]).reshape(-1, case.r)
    weights = np.abs(case.target.ravel()) ** 2 / case.d
    covariance = (differences.T * weights) @ differences
    require(np.max(np.abs(covariance - expected_covariance)) < TOL, case.name + ": covariance")
    maximum_shift = np.max(np.linalg.norm(differences, axis=1))
    eigenvalues = np.linalg.eigvalsh(covariance)
    lower_metric = math.sqrt(eigenvalues[0] / 2)
    upper_metric = math.sqrt(eigenvalues[-1])
    patch_side = 1 / (4 * maximum_shift * math.sqrt(case.r))
    discrepancy = 0.0
    counts = []

    for spacing_inverse in (32, 64, 128):
        coordinates = range(math.floor(patch_side * spacing_inverse) + 1)
        lattice = np.array(list(product(coordinates, repeat=case.r))) / spacing_inverse
        offsets = lattice - lattice[0]
        overlaps = np.array([overlap(case, point) for point in offsets])
        independent = np.array([analytic_overlap(case, point) for point in offsets])
        discrepancy = max(discrepancy, float(np.max(np.abs(overlaps - independent))))
        require(discrepancy < TOL, case.name + ": independent overlap formulas")

        phase_lengths = np.linalg.norm(offsets, axis=1)
        distances = np.sqrt(np.maximum(0, 1 - np.abs(overlaps) ** 2))
        distances[0] = 0.0
        require(np.all(distances + TOL >= lower_metric * phase_lengths), case.name + ": local lower metric")
        require(np.all(distances <= upper_metric * phase_lengths + TOL), case.name + ": local upper metric")

        pair_offsets = lattice[:, None, :] - lattice[None, :, :]
        phases = pair_offsets @ differences.T
        pair_overlaps = np.exp(-1j * phases) @ weights
        pair_distances = np.sqrt(np.maximum(0, 1 - np.abs(pair_overlaps) ** 2))
        # The analytical formula gives exactly zero on the diagonal.
        np.fill_diagonal(pair_distances, 0.0)
        for radius_units in (0.5, 1, 2, 4):
            radius = radius_units / spacing_inverse
            ball_maximum = int(np.max(np.count_nonzero(pair_distances <= radius + TOL, axis=1)))
            limit = (2 + 2 * spacing_inverse * radius / lower_metric) ** case.r
            require(ball_maximum <= limit, case.name + ": local candidate count")
            counts.append({
                "grid_spacing_inverse": spacing_inverse,
                "labels": len(lattice),
                "radius_grid_units": radius_units,
                "maximum_labels_in_ball": ball_maximum,
                "upper_bound": limit,
            })
    return {
        "case": case.name,
        "active_rank": case.r,
        "covariance_eigenvalues": eigenvalues.tolist(),
        "maximum_overlap_discrepancy": discrepancy,
        "local_counts": counts,
    }


def first_candidate(mask: np.ndarray) -> np.ndarray:
    return np.argmax(mask, axis=-1)


def first_covering_scale(distances: np.ndarray, radii: np.ndarray) -> np.ndarray:
    thresholds = 2 * radii
    return np.searchsorted(thresholds, distances, side="left")


def verify_decoder(rank: int, width: int) -> dict:
    lattice = np.array(list(product(range(width), repeat=rank)))
    labels = len(lattice)
    distances = np.linalg.norm(lattice[:, None, :] - lattice[None, :, :], axis=-1)
    last_scale = math.ceil(math.log(float(np.max(distances)), 4))
    radii = 4.0 ** np.arange(last_scale + 1)
    admissible = [distances <= radius for radius in radii]
    q_by_pair = first_covering_scale(distances, radii)
    joint_mass = np.zeros((labels, labels))
    tail_by_true_label = np.zeros((labels, last_scale))
    truths = np.arange(labels)
    true_grid = np.broadcast_to(truths[:, None], (labels, labels))

    # A uniform fake label replaces every estimate at and after a random
    # point of the coarse-to-fine experiment. The shared corruption can
    # cause the finest estimates to be strongly dependent.
    perfect = first_candidate(admissible[0])
    joint_mass[truths, perfect] = 0.75 / labels
    for corruption_scale in range(last_scale):
        probability = 2 ** (-corruption_scale - 2)
        if corruption_scale + 1 < last_scale:
            probability /= 2
        coarse = admissible[corruption_scale + 1]
        decoded = np.broadcast_to(first_candidate(coarse)[:, None], (labels, labels)).copy()
        for scale in range(corruption_scale, -1, -1):
            # Candidate labels must be near both the true coarse estimate
            # and the shared fake estimate at this fine scale.
            mask = coarse[:, None, :] & admissible[scale][None, :, :]
            nonempty = np.any(mask, axis=-1)
            decoded[nonempty] = first_candidate(mask)[nonempty]
        np.add.at(joint_mass, (true_grid, decoded), probability / labels ** 2)
        error_scales = q_by_pair[true_grid, decoded]
        for scale in range(last_scale):
            tail_by_true_label[:, scale] += probability * np.mean(error_scales > scale, axis=1)

    tail_bound = 2.0 ** (-np.arange(last_scale) - 2)
    worst_tail = np.max(tail_by_true_label, axis=0)
    require(np.all(worst_tail <= tail_bound + TOL), "decoder tail exceeds coarse-prefix corruption")
    require(np.allclose(joint_mass.sum(axis=1), 1 / labels, atol=TOL), "uniform packing prior")
    decoded_mass = joint_mass.sum(axis=0)
    x, y = np.nonzero(joint_mass)
    entropy = float(-np.sum(joint_mass[x, y] * np.log2(joint_mass[x, y] / decoded_mass[y])))
    mean_scale = float(np.sum(joint_mass * q_by_pair))
    analytical_bound = 1 + rank * math.log2(5) + (1 + 2 * rank) * mean_scale
    require(entropy <= analytical_bound + TOL, "localization count must bound conditional entropy")
    require(float(np.trace(joint_mass)) < 1 - TOL, "exercise exact-label decoding failures")
    return {
        "rank": rank,
        "grid_side": width,
        "labels": labels,
        "worst_conditional_scale_tail": worst_tail.tolist(),
        "prefix_corruption_bound": tail_bound.tolist(),
        "mean_error_scale": mean_scale,
        "conditional_label_entropy_bits": entropy,
        "conditional_entropy_bound_bits": analytical_bound,
        "exact_label_success": float(np.trace(joint_mass)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, default=Path(__file__).with_name("converse_results.json")
    )
    args = parser.parse_args()
    expected_covariances = {
        "qubit_hadamard": np.array([[0.5]]),
        "qutrit_fourier_irrational": np.array([[4, -2], [-2, 4]]) / 9,
        "qutrit_spectator": np.array([[1 / 3]]),
    }
    geometry = [
        verify_geometry(case, expected_covariances[case.name])
        for case in cases()
        if case.name in expected_covariances
    ]
    decoder = [verify_decoder(rank, width) for rank in (1, 2) for width in (4, 8, 16)]
    data = {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scope": "Finite checks of local geometry and a synthetic correlated-readout law.",
        "geometry": geometry,
        "decoder": decoder,
    }
    args.output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Passed {len(geometry)} geometry models and {len(decoder)} decoder grids.")


if __name__ == "__main__":
    main()
