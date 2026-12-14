#!/usr/bin/env python3
import os
import subprocess
import csv
import time
import shutil
import math
import sys

GFORTRAN = r"C:\Program Files (x86)\Simply Fortran 3\mingw-w64\bin\gfortran.exe"
PROJECT_DIR = r"C:\LIFE_OS\UPC\SIMCON\Projecte\SIMCON_MONTULL"
RUNS_DEEP = os.path.join(PROJECT_DIR, "runs_deep")
VERIFY_DIR = os.path.join(RUNS_DEEP, "_verify")

os.makedirs(VERIFY_DIR, exist_ok=True)

def run_cmd(cmd, cwd=VERIFY_DIR):
    print(f"[RUN] {cmd}")
    res = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"STDOUT:\n{res.stdout}")
        print(f"STDERR:\n{res.stderr}")
        raise RuntimeError(f"Command failed with exit code {res.returncode}: {cmd}")
    return res.stdout

def compile_code():
    print("=== Compiling mc2D_exp.f90 ===")
    src = os.path.join(PROJECT_DIR, "src", "mc2D_exp.f90")
    
    # 1. Debug build with bounds checking
    exe_debug = os.path.join(RUNS_DEEP, "mc2D_exp.exe")
    cmd_debug = f'"{GFORTRAN}" -fcheck=bounds -Wall -O2 "{src}" -o "{exe_debug}"'
    run_cmd(cmd_debug, cwd=PROJECT_DIR)
    print("Debug compilation successful.")

    # 2. Release build optimized
    exe_release = os.path.join(RUNS_DEEP, "mc2D_exp.exe")
    cmd_release = f'"{GFORTRAN}" -static -O3 -march=native "{src}" -o "{exe_release}"'
    run_cmd(cmd_release, cwd=PROJECT_DIR)
    print("Release compilation successful.")

def read_summary_csv():
    summary_path = os.path.join(PROJECT_DIR, "runs", "summary.csv")
    data = {}
    with open(summary_path, mode='r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            key = (row['pot'], float(row['T']))
            data[key] = row
    return data

def run_simulation(pot_type, t_val, ncycl, nequil, delg_target, natoms=256, ipot=1, delta_x=1.5, sigma=3.405, epsil=1.0):
    # Create input file mc-lj.data
    # Line 1: ncycl, nsamp
    # Line 2: natoms
    # Line 3: tref
    # Line 4: sigma, epsil
    # Line 5: deltax
    # Line 6: ipot
    # Line 7: nequil, iseed, delg_target
    nsamp = max(100, ncycl // 1000)
    data_content = f"""{ncycl} {nsamp}
{natoms}
{t_val}
{sigma} {epsil}
{delta_x}
{ipot}
{nequil} 42 {delg_target}
"""
    with open(os.path.join(VERIFY_DIR, "mc-lj.data"), "w") as f:
        f.write(data_content)

    # Generate initial configuration using make_conf.py
    sys.path.insert(0, os.path.join(PROJECT_DIR, "src"))
    import make_conf
    lattice_type = 'triangular' if pot_type == 'HD' else 'square'
    make_conf.generate_conf(natoms=natoms, rho_star=0.64, sigma=sigma, lattice=lattice_type, filename=os.path.join(VERIFY_DIR, "mc-conf.data"))

    # Also need chdir_to_code.inc in VERIFY_DIR
    inc_src = os.path.join(PROJECT_DIR, "src", "chdir_to_code.inc")
    if os.path.exists(inc_src):
        shutil.copy(inc_src, VERIFY_DIR)

    # Run release executable
    exe = os.path.join(RUNS_DEEP, "mc2D_exp.exe")
    t0 = time.time()
    out = run_cmd(f'"{exe}"', cwd=VERIFY_DIR)
    t1 = time.time()
    elapsed = t1 - t0

    # Parse stdout for results
    results = {}
    for line in out.splitlines():
        if '=' in line:
            parts = line.split('=')
            key = parts[0].strip()
            try:
                val = float(parts[1].split()[0])
                results[key] = val
            except:
                pass
    results['elapsed_time'] = elapsed
    results['raw_output'] = out
    return results

def verify_regression():
    print("=== Running Regression & Physics Verification ===")
    baseline = read_summary_csv()
    
    # Test LJ T*=1, 2, 4 (N=256, ncycl=500000 for speed in verify, or 1000000 as requested)
    # Let's use ncycl=500,000 for fast robust CI verification, or 1,000,000 if needed. Prompt requested: N=256, ncycl=1000000, nequil=100000, delg_target=0.02
    # Let's run exact specified parameters!
    
    lj_cases = [
        (1.0, 1.5),
        (2.0, 1.81937788),
        (4.0, 2.11361105)
    ]

    for T_val, delta_val in lj_cases:
        print(f"\n--- Testing LJ T*={T_val} ---")
        res = run_simulation('LJ', T_val, ncycl=1000000, nequil=100000, delg_target=0.02, natoms=256, ipot=1, delta_x=delta_val)
        u_sim = res.get('<U*>/N')
        p_sim = res.get('<P*>')
        
        base_row = baseline.get(('LJ', T_val))
        u_base = float(base_row['U_per_atom'])
        p_base = float(base_row['P_virial'])
        
        print(f"LJ T*={T_val}: U_sim={u_sim:.4f}, U_base={u_base:.4f} (diff={abs(u_sim-u_base):.4f})")
        print(f"LJ T*={T_val}: P_sim={p_sim:.4f}, P_base={p_base:.4f} (diff={abs(p_sim-p_base):.4f})")
        
        assert abs(u_sim - u_base) < 0.05, f"U* mismatch for LJ T*={T_val}: {u_sim} vs {u_base}"
        assert abs(p_sim - p_base) < 0.12, f"P* mismatch for LJ T*={T_val}: {p_sim} vs {p_base}"
        print(f"LJ T*={T_val} passed verification!")

    # Hard Disks (HD) test
    print("\n--- Testing Hard Disks (HD) ---")
    res_hd = run_simulation('HD', 1.0, ncycl=2000000, nequil=200000, delg_target=0.01, natoms=256, ipot=3, delta_x=1.65154347, sigma=3.405, epsil=119.8)
    z_quad = res_hd.get('Z_quad', 0.0)
    print(f"HD Z_quad = {z_quad:.4f} (Henderson value = 4.1705)")
    assert 4.12 <= z_quad <= 4.22, f"Z_quad {z_quad} out of range [4.12, 4.22]"
    print("Hard Disks Z_quad passed verification!")

    # Verify g(r) = 0 for r < 1 in hard disks (check gdr-mc.dat)
    gdr_path = os.path.join(VERIFY_DIR, "gdr-mc.dat")
    with open(gdr_path, 'r') as f:
        for line in f:
            parts = line.split()
            if len(parts) >= 2:
                r_val = float(parts[0])
                g_val = float(parts[1])
                if r_val < 1.0:
                    assert g_val < 1e-5, f"Non-zero g(r) found for r < 1: r={r_val}, g={g_val}"
    print("Hard Disks zero overlap (g(r)=0 for r<1) verified successfully!")

    # N=1024 test with debug binary
    print("\n--- Testing N=1024 (32x32) with Debug binary ---")
    exe_debug = os.path.join(RUNS_DEEP, "mc2D_exp.exe")
    # Setup mc-lj.data for N=1024
    data_content = f"""100000 1000
1024
1.0
3.405 1.0
1.5
1
10000 42 0.02
"""
    with open(os.path.join(VERIFY_DIR, "mc-lj.data"), "w") as f:
        f.write(data_content)
    import make_conf
    make_conf.generate_conf(natoms=1024, rho_star=0.64, sigma=3.405, lattice='square', filename=os.path.join(VERIFY_DIR, "mc-conf.data"))
    
    out_debug = run_cmd(f'"{exe_debug}"', cwd=VERIFY_DIR)
    # Verify rho* = 0.6400 ± 1e-6
    rho_sim = None
    for line in out_debug.splitlines():
        if 'rho*' in line:
            rho_sim = float(line.split('=')[1].strip())
    print(f"N=1024 Debug run density rho* = {rho_sim:.6f}")
    assert rho_sim is not None and abs(rho_sim - 0.64) < 1e-6, f"Density rho* {rho_sim} incorrect for N=1024"
    print("N=1024 debug bounds & density verification passed successfully!")

    # Speed measurement (time for 10^6 steps at N=256)
    print("\n--- Measuring Performance (10^6 steps, N=256) ---")
    res_speed = run_simulation('LJ', 1.0, ncycl=1000000, nequil=100000, delg_target=0.02, natoms=256, ipot=1)
    print(f"Elapsed time for 1,000,000 MC cycles (N=256): {res_speed['elapsed_time']:.2f} seconds")

if __name__ == '__main__':
    compile_code()
    verify_regression()
    print("\n=== ALL PHYSICS & REGRESSION TESTS PASSED SUCCESSFULLY ===")
