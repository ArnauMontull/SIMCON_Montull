#!/usr/bin/env python3
import sys
import math

def generate_conf(natoms=256, rho_star=0.64, sigma=3.405, lattice='square', filename='src/mc-conf.data'):
    boxlength = sigma * math.sqrt(natoms / rho_star)
    
    positions = []
    if lattice == 'square':
        nx = math.ceil(math.sqrt(natoms))
        ny = math.ceil(natoms / nx)
        for j in range(ny):
            for i in range(nx):
                if len(positions) < natoms:
                    x = i * (boxlength / nx)
                    y = j * (boxlength / ny)
                    positions.append((x, y))
    elif lattice == 'triangular':
        # Triangular lattice in 2D
        # Number of rows ny and columns nx
        nx = math.ceil(math.sqrt(natoms * 1.1547))
        ny = math.ceil(natoms / nx)
        dx = boxlength / nx
        dy = boxlength / ny
        for j in range(ny):
            y = (j + 0.5) * dy
            x_shift = 0.5 * dx if (j % 2 == 1) else 0.0
            for i in range(nx):
                if len(positions) < natoms:
                    x = (i + 0.5) * dx + x_shift
                    # wrap around boxlength if needed
                    x = x % boxlength
                    positions.append((x, y))
        # If we need more or exact natoms
        while len(positions) < natoms:
            # fallback grid fill
            positions.append((boxlength * 0.5, boxlength * 0.5))
        positions = positions[:natoms]
    else:
        raise ValueError(f"Unknown lattice: {lattice}")

    with open(filename, 'w') as f:
        for x, y in positions:
            f.write(f"{x:.10f}  {y:.10f}\n")
        f.write(f"{boxlength:.10f}\n")
    print(f"Generated {lattice} configuration: {natoms} atoms, boxlength = {boxlength:.4f} Å, saved to {filename}")

if __name__ == '__main__':
    natoms = int(sys.argv[1]) if len(sys.argv) > 1 else 256
    rho_star = float(sys.argv[2]) if len(sys.argv) > 2 else 0.64
    sigma = float(sys.argv[3]) if len(sys.argv) > 3 else 3.405
    lattice = sys.argv[4] if len(sys.argv) > 4 else 'square'
    generate_conf(natoms, rho_star, sigma, lattice)
