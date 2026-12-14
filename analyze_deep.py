import os
import json
import glob
import pathlib
import numpy as np
from scipy.integrate import quad

RUNS_DIR = r"C:\LIFE_OS\UPC\SIMCON\Projecte\SIMCON_MONTULL\runs_deep"
METRICS_JSON = os.path.join(RUNS_DIR, "analysis_metrics.json")
SUMMARY_MD = os.path.join(RUNS_DIR, "analysis_summary.md")

def block_average(data, n_blocks=10):
    if len(data) < n_blocks:
        n_blocks = max(1, len(data))
    if n_blocks <= 1:
        return float(np.mean(data)), 0.0
    split_data = np.array_split(data, n_blocks)
    block_means = [np.mean(b) for b in split_data if len(b) > 0]
    mean_val = np.mean(data)
    err = np.std(block_means, ddof=1) / np.sqrt(len(block_means)) if len(block_means) > 1 else 0.0
    return float(mean_val), float(err)

def barker_henderson_diameter(T, pot):
    if pot != "WCA":
        return 1.0
    # WCA potential u(r) = 4 * ((1/r)^12 - (1/r)^6) + 1 for r <= 2^(1/6), else 0
    r_cut = 2.0**(1.0/6.0)
    def integrand(r):
        if r >= r_cut:
            u = 0.0
        else:
            inv6 = (1.0 / r)**6
            u = 4.0 * inv6 * (inv6 - 1.0) + 1.0
        return 1.0 - np.exp(-u / T)
    val, _ = quad(integrand, 0.0, r_cut)
    return val

def z_henderson(eta):
    return (1.0 + eta**2 / 8.0) / ((1.0 - eta)**2)

def z_spt(eta):
    return 1.0 / ((1.0 - eta)**2)

def analyze_run(run_path):
    p = pathlib.Path(run_path)
    meta_file = p / "meta.json"
    if not meta_file.exists():
        return None
    
    with open(meta_file, "r") as f:
        meta = json.load(f)
        
    nequil = meta.get("nequil", 0)
    N = meta.get("N", 256)
    T = meta.get("T", 1.0)
    rho = meta.get("rho", 0.6)
    pot = meta.get("pot", "LJ")
    
    # 1. Energy & Pressure
    energy_file = p / "energy-mc.dat"
    pressure_file = p / "pressure-mc.dat"
    
    u_mean, u_err, cv_ex = 0.0, 0.0, 0.0
    if energy_file.exists():
        arr = np.loadtxt(energy_file)
        if arr.size > 0:
            if arr.ndim == 1:
                arr = arr.reshape(-1, 2)
            icycl = arr[:, 0]
            u_vals = arr[:, 1] # u = U* / N
            mask = icycl > nequil
            u_post = u_vals[mask] if np.any(mask) else u_vals
            if len(u_post) > 0:
                u_mean, u_err = block_average(u_post, 10)
                # Cv_ex / (N k_B) = N * Var(u) / T^2
                var_u = np.var(u_post, ddof=1) if len(u_post) > 1 else 0.0
                cv_ex = float(N * var_u / (T**2))

    p_mean, p_err = 0.0, 0.0
    if pressure_file.exists():
        arr = np.loadtxt(pressure_file)
        if arr.size > 0:
            if arr.ndim == 1:
                arr = arr.reshape(-1, 2)
            icycl = arr[:, 0]
            p_vals = arr[:, 1]
            mask = icycl > nequil
            p_post = p_vals[mask] if np.any(mask) else p_vals
            if len(p_post) > 0:
                p_mean, p_err = block_average(p_post, 10)

    # 2. g(r) structure
    gdr_file = p / "gdr-mc.dat"
    g_metrics = {}
    r_min1 = 1.5 # default fallback
    if gdr_file.exists():
        garr = np.loadtxt(gdr_file)
        if garr.size > 0:
            if garr.ndim == 1:
                garr = garr.reshape(-1, 2)
            r_arr = garr[:, 0]
            g_arr = garr[:, 1]
            
            # Peak 1 in [0.95, 1.50] (contact/first coordination shell)
            r_peak1 = 1.10
            mask1 = (r_arr >= 0.95) & (r_arr <= 1.50)
            if np.any(mask1):
                idx1 = np.where(mask1)[0]
                sub_r = r_arr[idx1]
                sub_g = g_arr[idx1]
                p_idx = np.argmax(sub_g)
                r_peak1 = float(sub_r[p_idx])
                g_metrics["r_peak1"] = r_peak1
                g_metrics["g_peak1"] = float(sub_g[p_idx])

            # Min 1 in [max(1.25, r_peak1 + 0.15), 2.05]
            mask_min1 = (r_arr >= max(1.25, r_peak1 + 0.15)) & (r_arr <= 2.05)
            if np.any(mask_min1):
                idx_m1 = np.where(mask_min1)[0]
                sub_r = r_arr[idx_m1]
                sub_g = g_arr[idx_m1]
                m_idx = np.argmin(sub_g)
                r_min1 = float(sub_r[m_idx])
                g_metrics["r_min1"] = r_min1
                g_metrics["g_min1"] = float(sub_g[m_idx])
                
            # Peak 2 in [1.7, 2.6]
            mask2 = (r_arr >= 1.7) & (r_arr <= 2.6)
            if np.any(mask2):
                idx2 = np.where(mask2)[0]
                sub_r = r_arr[idx2]
                sub_g = g_arr[idx2]
                p2_idx = np.argmax(sub_g)
                g_metrics["r_peak2"] = float(sub_r[p2_idx])
                g_metrics["g_peak2"] = float(sub_g[p2_idx])
                
            # Coordination number n1 = 2 pi rho * int_0^{r_min1} r g(r) dr
            mask_int = r_arr <= r_min1
            if np.any(mask_int):
                r_int = r_arr[mask_int]
                integrand = r_int * g_arr[mask_int]
                integral = np.trapezoid(integrand, r_int) if hasattr(np, 'trapezoid') else np.sum(integrand) * (r_int[1] - r_int[0]) if len(r_int) > 1 else 0.0
                g_metrics["n1"] = float(2.0 * np.pi * rho * integral)
                
            # Tail mean in [4.2, 5.0]
            mask_tail = (r_arr >= 4.2) & (r_arr <= 5.0)
            if np.any(mask_tail):
                g_metrics["g_tail_mean"] = float(np.mean(g_arr[mask_tail]))

            # HD specific fits if pot == "HD"
            if pot == "HD":
                # g at sigma+ (r in [1.0, 1.2])
                mask_hd = (r_arr >= 1.0) & (r_arr <= 1.2)
                if np.any(mask_hd):
                    r_hd = r_arr[mask_hd]
                    g_hd = g_arr[mask_hd]
                    # linear fit
                    poly_lin = np.polyfit(r_hd, g_hd, 1)
                    g_sigma_lin = float(poly_lin[0] * 1.0 + poly_lin[1])
                    Z_lin = float(1.0 + 0.5 * np.pi * rho * g_sigma_lin)
                    g_metrics["g_sigma_lin"] = g_sigma_lin
                    g_metrics["Z_lin"] = Z_lin
                    
                    # exponential fit ln g(r)
                    valid_log = g_hd > 0
                    if np.any(valid_log):
                        poly_exp = np.polyfit(r_hd[valid_log], np.log(g_hd[valid_log]), 1)
                        g_sigma_exp = float(np.exp(poly_exp[1] + poly_exp[0] * 1.0))
                        g_metrics["g_sigma_exp"] = g_sigma_exp
                        g_metrics["Z_exp"] = float(1.0 + 0.5 * np.pi * rho * g_sigma_exp)

                mask_below = r_arr < 1.0
                if np.any(mask_below):
                    g_metrics["max_g_below_1"] = float(np.max(g_arr[mask_below]))

    # 3. Bond-orientational order psi6 from newconf.data
    psi6_global = 0.0
    psi6_local = 0.0
    conf_file = p / "newconf.data"
    if conf_file.exists():
        try:
            coords = []
            box_line = None
            with open(conf_file, "r") as cf:
                for line in cf:
                    parts = line.strip().split()
                    if len(parts) >= 2:
                        try:
                            coords.append([float(parts[0]), float(parts[1])])
                        except ValueError:
                            pass
                    elif len(parts) == 1:
                        try:
                            box_line = float(parts[0])
                        except ValueError:
                            pass
            if len(coords) > 0:
                carr = np.array(coords)
                num_atoms = len(carr)
                L = box_line if (box_line is not None and box_line > 0) else 3.405 * np.sqrt(num_atoms / rho)
                
                psi6_j_list = []
                psi6_vals_local = []
                for i in range(num_atoms):
                    xi, yi = carr[i]
                    dx = carr[:, 0] - xi
                    dy = carr[:, 1] - yi
                    dx = dx - L * np.round(dx / L)
                    dy = dy - L * np.round(dy / L)
                    dists = np.sqrt(dx**2 + dy**2)
                    dists[i] = 1e9
                    nn_idx = np.argsort(dists)[:6]
                    angles = np.arctan2(dy[nn_idx], dx[nn_idx])
                    psi6_i = np.mean(np.exp(1j * 6.0 * angles))
                    psi6_j_list.append(psi6_i)
                    psi6_vals_local.append(np.abs(psi6_i))
                
                psi6_global = float(np.abs(np.mean(psi6_j_list)))
                psi6_local = float(np.mean(psi6_vals_local))
        except Exception as e:
            print(f"Error computing psi6 for {run_path}: {e}")

    # 4. Analytical literature metrics
    analyt = {}
    eta = float(np.pi / 4.0 * rho)
    analyt["eta"] = eta
    analyt["Z_SPT"] = float(z_spt(eta))
    analyt["Z_Henderson"] = float(z_henderson(eta))
    
    if pot == "WCA":
        dBH = barker_henderson_diameter(T, "WCA")
        eta_eff = float(np.pi / 4.0 * rho * dBH**2)
        analyt["dBH"] = float(dBH)
        analyt["eta_eff"] = eta_eff
        analyt["P_BH"] = float(rho * T * z_henderson(eta_eff))

    return {
        "run_path": str(p.relative_to(RUNS_DIR)),
        "meta": meta,
        "U_mean": u_mean,
        "U_err": u_err,
        "Cv_ex": cv_ex,
        "P_mean": p_mean,
        "P_err": p_err,
        "g_metrics": g_metrics,
        "psi6_global": psi6_global,
        "psi6_local": psi6_local,
        "analytical": analyt
    }

def main():
    base_p = pathlib.Path(RUNS_DIR)
    completed_runs = []
    
    for flag in base_p.glob("**/DONE.flag"):
        run_dir = flag.parent
        if any(part.startswith("_") for part in run_dir.relative_to(base_p).parts):
            continue
        res = analyze_run(run_dir)
        if res is not None:
            completed_runs.append(res)
            
    print(f"Analyzed {len(completed_runs)} completed runs.")
    
    # Save metrics json
    output_data = {
        "total_completed": len(completed_runs),
        "runs": completed_runs
    }
    with open(METRICS_JSON, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2)
        
    # Generate markdown summary
    md_lines = [
        "# Deep Monte Carlo Simulation Analysis",
        "",
        f"Total completed runs analyzed: **{len(completed_runs)}**.",
        "",
        "## Summary Table",
        "",
        "| Run Path | Pot | T | rho | U_mean | P_mean | Cv_ex | psi6_global | psi6_local |",
        "|---|---|---|---|---|---|---|---|---|"
    ]
    
    for r in completed_runs:
        m = r["meta"]
        path_str = r["run_path"]
        pot = m.get("pot", "")
        T = m.get("T", 0)
        rho = m.get("rho", 0)
        u = r["U_mean"]
        press = r["P_mean"]
        cv = r["Cv_ex"]
        psi6g = r["psi6_global"]
        psi6l = r["psi6_local"]
        md_lines.append(f"| `{path_str}` | {pot} | {T} | {rho} | {u:.4f} | {press:.4f} | {cv:.4f} | {psi6g:.4f} | {psi6l:.4f} |")
        
    with open(SUMMARY_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")
        
    print(f"Saved metrics to {METRICS_JSON}")
    print(f"Saved summary to {SUMMARY_MD}")

if __name__ == "__main__":
    main()
