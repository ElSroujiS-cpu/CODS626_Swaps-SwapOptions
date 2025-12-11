import math
import matplotlib.pyplot as plt

# ---------- Helper functions ----------

def norm_cdf(x: float) -> float:
    """Standard normal CDF using math.erf."""
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))

def discount_factor(r: float, t: float) -> float:
    """Simple annual-compounding discount factor P(0,t)."""
    return 1.0 / (1.0 + r) ** t

def d1_d2(S0: float, K: float, sigma: float, T0: float):
    """Compute d1 and d2 for the Black formula."""
    if S0 <= 0.0 or K <= 0.0:
        raise ValueError("S0 and K must be strictly positive.")
    denom = sigma * math.sqrt(T0)
    d1 = (math.log(S0 / K) + 0.5 * sigma * sigma * T0) / denom
    d2 = d1 - denom
    return d1, d2

def annuity_flat(r: float, payment_times):
    """Fixed-leg annuity under a flat curve r with unit year-fractions."""
    return sum(discount_factor(r, t) for t in payment_times)

# ---------- Black formulas ----------

def black_payer_swaption_simplified(notional: float,
                                    S0: float,
                                    K: float,
                                    T0: float,
                                    r: float,
                                    sigma: float) -> float:
    """
    Simplified Black-style payer swaption:
        V0 = N * P(0,T0) * [ S0 * N(d1) - K * N(d2) ]
    """
    P0T = discount_factor(r, T0)
    d1, d2 = d1_d2(S0, K, sigma, T0)
    Nd1 = norm_cdf(d1)
    Nd2 = norm_cdf(d2)
    return notional * P0T * (S0 * Nd1 - K * Nd2)

def black_payer_swaption_full(notional: float,
                              S0: float,
                              K: float,
                              T0: float,
                              r: float,
                              sigma: float,
                              payment_times) -> float:
    """
    Full market-standard annuity-scaled Black payer swaption:
        V0 = N * A0 * [ S0 * N(d1) - K * N(d2) ],
    where A0 is the fixed-leg annuity.
    """
    A0 = annuity_flat(r, payment_times)
    d1, d2 = d1_d2(S0, K, sigma, T0)
    Nd1 = norm_cdf(d1)
    Nd2 = norm_cdf(d2)
    return notional * A0 * (S0 * Nd1 - K * Nd2)

# ---------- Main script ----------

def main():
    # Base-case parameters (matching the report)
    notional = 1_000_000.0
    S0_base = 0.03   # forward swap rate
    K = 0.03         # strike
    T0 = 1.0         # option maturity (years)
    r = 0.03         # flat risk-free rate
    sigma_base = 0.20
    payment_times = [2, 3, 4, 5]  # fixed-leg payment dates in years

    # --- Base-case comparison ---
    V_simpl = black_payer_swaption_simplified(notional, S0_base, K, T0, r, sigma_base)
    V_full = black_payer_swaption_full(notional, S0_base, K, T0, r, sigma_base, payment_times)

    print("=== Base-case payer swaption comparison ===")
    print(f"Notional N            = {notional:,.0f}")
    print(f"S0 = {S0_base:.4f}, K = {K:.4f}, T0 = {T0:.2f}, r = {r:.4f}, sigma = {sigma_base:.4f}")
    print(f"Simplified annuity:   P(0,1) = {discount_factor(r, T0):.6f}")
    print(f"Full annuity A0       = {annuity_flat(r, payment_times):.6f}")
    print(f"Simplified price      = {V_simpl:,.2f} ({100.0 * V_simpl / notional:.3f}% of notional)")
    print(f"Full-annuity price    = {V_full:,.2f} ({100.0 * V_full / notional:.3f}% of notional)")
    print()

    # --- Volatility sensitivity ---
    sigmas = [0.10, 0.20, 0.30]
    simpl_vol_prices = []
    full_vol_prices = []

    print("=== Volatility sensitivity (S0 fixed at 3%) ===")
    print("sigma   SimplifiedPrice   Simplified%   FullPrice     Full%")
    for sigma in sigmas:
        Vs = black_payer_swaption_simplified(notional, S0_base, K, T0, r, sigma)
        Vf = black_payer_swaption_full(notional, S0_base, K, T0, r, sigma, payment_times)
        simpl_vol_prices.append(Vs)
        full_vol_prices.append(Vf)
        print(f"{sigma:4.2f}   {Vs:14,.2f}   {100.0*Vs/notional:9.3f}%   "
              f"{Vf:11,.2f}   {100.0*Vf/notional:6.3f}%")
    print()

    # --- Forward rate sensitivity ---
    S0_list = [0.02, 0.025, 0.03, 0.035, 0.04]
    simpl_S0_prices = []
    full_S0_prices = []

    print("=== Forward-rate sensitivity (sigma fixed at 20%) ===")
    print("  S0    SimplifiedPrice   Simplified%   FullPrice     Full%")
    for S0 in S0_list:
        Vs = black_payer_swaption_simplified(notional, S0, K, T0, r, sigma_base)
        Vf = black_payer_swaption_full(notional, S0, K, T0, r, sigma_base, payment_times)
        simpl_S0_prices.append(Vs)
        full_S0_prices.append(Vf)
        print(f"{S0:4.3f}   {Vs:14,.2f}   {100.0*Vs/notional:9.3f}%   "
              f"{Vf:11,.2f}   {100.0*Vf/notional:6.3f}%")

    # --- Plot: price vs volatility ---
    plt.figure()
    plt.plot(sigmas, simpl_vol_prices, marker="o", label="Simplified Black")
    plt.plot(sigmas, full_vol_prices, marker="o", linestyle="--", label="Full-annuity Black")
    plt.xlabel("Volatility σ")
    plt.ylabel("Payer swaption price")
    plt.title("Payer swaption price vs volatility")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("vol_sensitivity_full_vs_simplified.png", dpi=300)
    plt.close()

    # --- Plot: price vs forward swap rate ---
    plt.figure()
    plt.plot(S0_list, simpl_S0_prices, marker="o", label="Simplified Black")
    plt.plot(S0_list, full_S0_prices, marker="o", linestyle="--", label="Full-annuity Black")
    plt.xlabel("Forward swap rate S0")
    plt.ylabel("Payer swaption price")
    plt.title("Payer swaption price vs forward swap rate")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("fwd_sensitivity_full_vs_simplified.png", dpi=300)
    plt.close()

if __name__ == "__main__":
    main()
