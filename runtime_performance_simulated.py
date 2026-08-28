#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sun Dec 17 00:29:49 2023

@author: balthasar
"""

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import subprocess
from pathlib import Path
import matplotlib as mpl

mpl.rcParams["svg.fonttype"] = "none"
mpl.rcParams["font.size"] = 5
mpl.rcParams["xtick.major.pad"] = 2
mpl.rcParams["ytick.major.pad"] = 2


GENERATE_DATA = True

REPEATS = 5


# MULTIS = (1, 10, 100, 500)
MULTIS = (1, 10, 100, 200, 500, 1000, 10000)
# MULTIS = (1, 10, 100, 200, 330, 500, 750, 1000, 2500, 5000, 7500, 10000)
algos = [
    "./quickseg 63 states.py",
    "./quickseg avx512.py",
    "./quickseg all.py",
    "./cbs.R",
    "./pcf.R",
]
a_names = [Path(a).stem for a in algos]

pointnum = np.array([M * 100 for M in MULTIS])

# %% generate

print("generate data")

if GENERATE_DATA:
    for MULTI in MULTIS:
        print(MULTI * 100)

        points = [
            np.random.binomial(n=200, p=0.5, size=40 * MULTI),
            np.random.binomial(n=300, p=0.5, size=10 * MULTI),
            np.random.binomial(n=200, p=0.5, size=20 * MULTI),
            np.random.binomial(n=100, p=0.5, size=15 * MULTI),
            np.random.binomial(n=200, p=0.5, size=15 * MULTI),
        ]

        points = np.abs(np.concatenate(points))
        pos = np.array([10 * i for i in range(len(points))])

        # fig = plt.figure()
        # ax = fig.add_subplot(111)
        # ax.scatter(pos, points, s=5, c="k")

        pd.DataFrame({"position": pos, "value": points}).to_csv(
            f"data/sim_{len(pos)}.tsv", sep="\t", index=False
        )

# %% runtime algos

runtime = {}

for a in algos:
    aname = Path(a).stem
    print(aname)
    runtime[aname] = np.zeros((len(MULTIS), REPEATS))

    try:
        for i, MULTI in enumerate(MULTIS):
            print(MULTI * 100)

            for j in range(REPEATS):
                out = subprocess.run(
                    [a, f"data/sim_{MULTI * 100}.tsv"],
                    capture_output=True,
                    text=True,
                )
                runtime[aname][i, j] = float(out.stdout)
    except:
        print(out.stderr)

# %% memory algos

memory = {}

for a in algos:
    aname = Path(a).stem
    print(aname)
    memory[aname] = np.zeros(len(MULTIS), dtype=int)
    for i, MULTI in enumerate(MULTIS):
        print(MULTI * 100)

        out = subprocess.run(
            [
                "/usr/bin/time",
                "-f",
                "%M",
                a,
                f"data/sim_{MULTI * 100}.tsv",
            ],
            capture_output=True,
            text=True,
        )

        try:
            memory[aname][i] = int(out.stderr)
        except:
            print(out.stderr)

# %% plot speed

fig = plt.figure(figsize=(182 / 25.4, 80 / 25.4), dpi=250)
ax1 = fig.add_subplot(121)

ax1.set_title("Segmentation runtime")

ax1.set_yscale("log")
ax1.set_xscale("log")

ax1.set_xlim(pointnum[0] - pointnum[0] / 10, pointnum[-1] + pointnum[-1] / 10)

# ax1.set_xticks(pointnum, labels=pointnum)
ax1.tick_params(axis="x", which="major")

ax1.set_ylabel("runtime [ms]")
ax1.set_xlabel("resolution")

ax1.spines[["right", "top"]].set_visible(False)

ax2 = fig.add_subplot(122)
ax2.set_title("Segmentation memory usage")


ax2.set_ylabel("memory [mb]")
ax2.set_xlabel("resolution")

ax2.set_xscale("log")

for a in runtime:
    aname = Path(a).stem

    ax1.errorbar(
        pointnum,
        np.mean(runtime[a], axis=1),
        yerr=np.std(runtime[a], axis=1),
        label=aname,
    )
    ax2.plot(pointnum, (memory[a] - memory[a][0]) / 1000, label=aname)

ax2.legend()

ax2.set_ylim(bottom=0)
ax2.spines[["right", "top"]].set_visible(False)

fig.savefig("plots/testresults.svg", bbox_inches="tight")
fig.savefig("plots/testresults.png", bbox_inches="tight")


runtimeDF = pd.DataFrame(
    {algo: np.median(runtime[algo], axis=1) for algo in runtime},
    index=pointnum,
)
memoryDF = pd.DataFrame(memory, index=pointnum)
