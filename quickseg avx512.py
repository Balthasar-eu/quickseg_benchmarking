#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sun Dec 17 00:59:32 2023

@author: balthasar
"""
import numpy as np
import pandas as pd
import quickseg
import time

import sys

inputf = sys.argv[1]

penalty = 20
if len(sys.argv) > 2:
    penalty = float(sys.argv[2])

s2 = np.arange(0,640,10)

df = pd.read_csv(inputf, sep="\t", header=0)

segarr = np.array(df["value"])

timestart = time.time()

breakstarts, breakends, breakval = quickseg.segment(values = segarr, segment_values = s2, penalty = penalty)

outdf = pd.DataFrame(
    {
        "start": breakstarts,
        "end": breakends,
        "bp_idx": list(range(len(breakval))),
        "x": breakval,
    }
)

timeend = time.time()

print((timeend - timestart) * 1000)

outdf.to_csv("out/custom.tsv", sep="\t", index=False)
