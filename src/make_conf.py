#!/usr/bin/env python3
import sys
import math

def min_distance(positions, boxlength):
    """Distancia minima entre pares con imagen minima, en las mismas unidades que boxlength."""
    best = float('inf')
    for i in range(len(positions)):
        for j in range(i + 1, len(positions)):
            dx = positions[i][0] - positions[j][0]
            dy = positions[i][1] - positions[j][1]
            dx -= boxlength * round(dx / boxlength)
            dy -= boxlength * round(dy / boxlength)
            best = min(best, math.hypot(dx, dy))
    return best


def generate_conf(natoms=256, rho_star=0.64, sigma=3.405, lattice='square', filename='src/mc-conf.data', hard=False):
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
        # Filas desplazadas medio paso. La distancia minima es boxlength/nx cuando nx = ny,
        # es decir sigma/sqrt(rho*), sin solapes para rho* < 1 si natoms es un cuadrado perfecto.
        nx = math.ceil(math.sqrt(natoms))
        ny = math.ceil(natoms / nx)
        dx = boxlength / nx
        dy = boxlength / ny
        for j in range(ny):
            x_shift = 0.5 * dx if (j % 2 == 1) else 0.0
            for i in range(nx):
                if len(positions) < natoms:
                    positions.append(((i * dx + x_shift) % boxlength, j * dy))
    else:
        raise ValueError(f"Unknown lattice: {lattice}")

    d_min = min_distance(positions, boxlength) / sigma
    if hard and d_min < 1.0:
        raise ValueError(f"Configuracion inicial con solapes: d_min = {d_min:.4f} sigma < 1 (rho* = {rho_star})")

    with open(filename, 'w') as f:
        for x, y in positions:
            f.write(f"{x:.10f}  {y:.10f}\n")
        f.write(f"{boxlength:.10f}\n")
    print(f"d_min = {d_min:.4f} sigma. Generated {lattice} configuration: {natoms} atoms, boxlength = {boxlength:.4f} Å, saved to {filename}")

if __name__ == '__main__':
    natoms = int(sys.argv[1]) if len(sys.argv) > 1 else 256
    rho_star = float(sys.argv[2]) if len(sys.argv) > 2 else 0.64
    sigma = float(sys.argv[3]) if len(sys.argv) > 3 else 3.405
    lattice = sys.argv[4] if len(sys.argv) > 4 else 'square'
    generate_conf(natoms, rho_star, sigma, lattice)
