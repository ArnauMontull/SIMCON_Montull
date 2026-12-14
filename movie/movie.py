import sys
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

name = sys.argv[1]   # lj, soft or hard
title = {"lj": "Lennard-Jones, T* = 4", "soft": "Soft disks, T* = 4", "hard": "Hard disks"}[name]
r = np.loadtxt(name + ".dat").reshape(-1, 256, 2)   # frame, particle, (x, y)

x, y = r[0].T / r[0].max()   # initial position, from 0 to 1
colors = np.column_stack([x, 0.9*(1 - y), 1 - x])   # red, green, blue

fig, ax = plt.subplots(figsize=(8, 8))
ax.set(xlim=(0, 20), ylim=(0, 20), aspect="equal")
disks = ax.scatter(r[0, :, 0], r[0, :, 1], s=490, lw=0, c=colors)

def update(k):
    disks.set_offsets(r[k])
    ax.set_title(f"{title}, sweep {k}")

anim = FuncAnimation(fig, update, frames=[0]*30 + list(range(len(r))), interval=33)
anim.save(name + ".mp4", fps=30)
