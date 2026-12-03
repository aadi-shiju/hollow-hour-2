import numpy as np
import matplotlib.pyplot as plt

# ================= STUDENT-MODIFIABLE SECTION =================
n_moles = 0.1        # mol
R = 8.314            # J/(mol K)
T_hot = 600.0        # K 
T_cold = 300.0       # K
gamma = 1.4          # diatomic gas
V1 = 0.002           # m^3
V2 = 0.006           # m^3
num_points = 500
# ==============================================================

def trapz(y, x):
    """Trapezoidal rule (own version, works on every NumPy version)."""
    y = np.asarray(y, dtype=float)
    x = np.asarray(x, dtype=float)
    return np.sum((y[1:] + y[:-1]) * (x[1:] - x[:-1]) / 2.0)

def carnot_cycle(n, R, Th, Tc, gamma, V1, V2, N):
    V3 = V2 * (Th / Tc) ** (1.0 / (gamma - 1.0))
    V4 = V1 * (Th / Tc) ** (1.0 / (gamma - 1.0))

    # 1 -> 2 : isothermal expansion at Th
    V_12 = np.linspace(V1, V2, N)
    P_12 = n * R * Th / V_12

    # 2 -> 3 : adiabatic expansion (Th -> Tc)
    V_23 = np.linspace(V2, V3, N)
    C_23 = (n * R * Th / V2) * V2 ** gamma
    P_23 = C_23 / V_23 ** gamma

    # 3 -> 4 : isothermal compression at Tc
    V_34 = np.linspace(V3, V4, N)
    P_34 = n * R * Tc / V_34

    # 4 -> 1 : adiabatic compression (Tc -> Th)
    V_41 = np.linspace(V4, V1, N)
    C_41 = (n * R * Tc / V4) * V4 ** gamma
    P_41 = C_41 / V_41 ** gamma

    W_12 = trapz(P_12, V_12)
    W_23 = trapz(P_23, V_23)
    W_34 = trapz(P_34, V_34)
    W_41 = trapz(P_41, V_41)

    W_net = W_12 + W_23 + W_34 + W_41
    Q_hot = W_12
    eta_num = W_net / Q_hot
    eta_theory = 1.0 - Tc / Th

    return {
        "V3": V3, "V4": V4,
        "V_12": V_12, "P_12": P_12,
        "V_23": V_23, "P_23": P_23,
        "V_34": V_34, "P_34": P_34,
        "V_41": V_41, "P_41": P_41,
        "W_12": W_12, "W_23": W_23,
        "W_34": W_34, "W_41": W_41,
        "W_net": W_net, "Q_hot": Q_hot,
        "eta_num": eta_num, "eta_theory": eta_theory,
    }

result = carnot_cycle(n_moles, R, T_hot, T_cold, gamma, V1, V2, num_points)

# Efficiency vs cold-reservoir temperature
T_cold_values = np.linspace(250, 500, 100)
eta_values = np.array([
    carnot_cycle(n_moles, R, T_hot, Tc, gamma, V1, V2, num_points)["eta_num"]
    for Tc in T_cold_values
])

temperature_ratio = T_cold_values / T_hot
slope, intercept = np.polyfit(temperature_ratio, eta_values, 1)
eta_fit = slope * temperature_ratio + intercept
deta_dTc = np.gradient(eta_values, T_cold_values)

# Integration error vs number of points
N_values = np.array([50, 100, 200, 500, 1000, 2000])
integration_errors = []
for N in N_values:
    r = carnot_cycle(n_moles, R, T_hot, T_cold, gamma, V1, V2, int(N))
    integration_errors.append(abs(r["eta_num"] - r["eta_theory"]))
integration_errors = np.array(integration_errors)
# errors can be exactly 0 (or ~1e-16 noise); a log axis cannot show 0, so floor it
integration_errors_plot = np.maximum(integration_errors, 1e-18)

print("===== Carnot Cycle Simulation =====")
print(f"Th = {T_hot:.2f} K, Tc = {T_cold:.2f} K")
print(f"V1 = {V1:.6f} m^3, V2 = {V2:.6f} m^3")
print(f"V3 = {result['V3']:.6f} m^3, V4 = {result['V4']:.6f} m^3")
print(f"W12 = {result['W_12']:.3f} J")
print(f"W23 = {result['W_23']:.3f} J")
print(f"W34 = {result['W_34']:.3f} J")
print(f"W41 = {result['W_41']:.3f} J")
print(f"Net work = {result['W_net']:.3f} J")
print(f"Heat input = {result['Q_hot']:.3f} J")
print(f"Numerical efficiency = {result['eta_num']:.5f}")
print(f"Theoretical efficiency = {result['eta_theory']:.5f}")
print(f"Fit: eta = {intercept:.3f} + ({slope:.3f})(Tc/Th)")

# ---------------- Plots ----------------
plt.figure(figsize=(8, 6))
plt.plot(result["V_12"], result["P_12"], label="1->2 Isothermal expansion")
plt.plot(result["V_23"], result["P_23"], label="2->3 Adiabatic expansion")
plt.plot(result["V_34"], result["P_34"], label="3->4 Isothermal compression")
plt.plot(result["V_41"], result["P_41"], label="4->1 Adiabatic compression")
plt.xlabel("Volume ($m^3$)")
plt.ylabel("Pressure (Pa)")
plt.title("P-V Diagram of Carnot Cycle")
plt.grid(True)
plt.legend()
plt.show()

plt.figure(figsize=(8, 5))
plt.plot(temperature_ratio, eta_values, label="Numerical efficiency")
plt.plot(temperature_ratio, eta_fit, "--", label="Linear fit")
plt.xlabel("Temperature ratio $T_c/T_h$")
plt.ylabel("Efficiency $\\eta$")
plt.title("Carnot Efficiency vs Temperature Ratio")
plt.grid(True)
plt.legend()
plt.show()

plt.figure(figsize=(8, 5))
plt.plot(T_cold_values, deta_dTc, label="$d\\eta/dT_c$")
plt.xlabel("Cold temperature $T_c$ (K)")
plt.ylabel("Derivative $d\\eta/dT_c$ (1/K)")
plt.title("Numerical Derivative of Efficiency")
plt.grid(True)
plt.legend()
plt.show()

plt.figure(figsize=(8, 5))
plt.loglog(N_values, integration_errors_plot, "o-", label="Efficiency error")
plt.xlabel("Number of integration points")
plt.ylabel("Absolute efficiency error")
plt.title("Numerical Integration Error")
plt.grid(True, which="both")
plt.legend()
plt.show()