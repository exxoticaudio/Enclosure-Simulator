import os
import base64
import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.special import j1, struve

st.set_page_config(page_title="Enclosure Simulator", layout="wide")

# --- CLEAN COMPACT STYLING ---
st.markdown("""
    <style>
        .block-container {
            padding-top: 2.5rem;
            padding-bottom: 1.0rem;
        }
        div[data-testid="stVerticalBlock"] > div {
            gap: 0.35rem;
        }
        label[data-testid="stWidgetLabel"] p {
            font-size: 0.82rem !important;
            margin-bottom: 0.05rem !important;
        }
        h3 {
            font-size: 1.05rem !important;
            padding-top: 0.15rem !important;
            padding-bottom: 0.15rem !important;
            margin-bottom: 0.1rem !important;
        }
        h4 {
            font-size: 0.92rem !important;
            color: #4da6ff;
            padding-top: 0.2rem !important;
            padding-bottom: 0.05rem !important;
            margin-bottom: 0 !important;
        }
    </style>
""", unsafe_allow_html=True)

# --- SIDEBAR: UNITS, DRIVE & TOPOLOGY ---
st.sidebar.header("1. Global Settings")
units = st.sidebar.radio("Measurement Units", ["Metric (mm, L, cm²)", "Imperial (in, ft³, in²)"])
is_imp = units.startswith("Imperial")

drive_mode = st.sidebar.selectbox("Input Drive Reference", ["1 Watt Nominal (sqrt(Re))", "2.83 Vrms Standard", "Custom Voltage (Vrms)"])
custom_v = st.sidebar.number_input("Custom Voltage (Vrms)", min_value=0.1, value=2.83, step=0.1)

st.sidebar.header("2. Enclosure Topology")
preset = st.sidebar.selectbox(
    "Select Enclosure Topology",
    ["Type O End-Firing", "Type Cv2", "Type O (Down-Firing Exit)", "Type A", "Custom Manual Network"]
)

# --- TOP HEADER WITH CENTERED LOGO & TITLES ---
logo_file = "Enclosure Simulator Logo.png"
if os.path.exists(logo_file):
    with open(logo_file, "rb") as f:
        logo_b64 = base64.b64encode(f.read()).decode()
    st.markdown(
        f"<div style='text-align: center; margin-bottom: 0.1rem;'>"
        f"<img src='data:image/png;base64,{logo_b64}' style='max-height: 75px; width: auto;'>"
        f"</div>",
        unsafe_allow_html=True
    )

st.markdown("<h1 style='text-align: center; font-size: 1.75rem; margin: 0.05rem 0 0 0; padding: 0; line-height: 1.15;'>Enclosure Simulator</h1>", unsafe_allow_html=True)
st.markdown(f"<div style='text-align: center; font-size: 1.05rem; font-weight: 600; color: #888888; margin: 0 0 0.25rem 0;'>{preset}</div>", unsafe_allow_html=True)
st.markdown("<hr style='margin: 0.2rem 0 0.5rem 0; border-color: rgba(128,128,128,0.25);'>", unsafe_allow_html=True)

PRESETS = {
    "Type O End-Firing": {
        "W": 574.0, "H_low": 180.0, "L_S1_S2": 458.0, "L_S2_S3": 1544.0, "L_S3_J": 184.0,
        "H_high": 368.0, "L_S6_S7": 288.0, "L_S7_S8": 434.0, "L_S8_J": 90.0,
        "H_exit": 368.0, "L_J_S5": 288.0, "bends": 2, "img": "diagram_type_o_end.png"
    },
    "Type Cv2": {
        "W": 574.0, "H_low": 107.0, "L_S1_S2": 540.0, "L_S2_S3": 1739.0, "L_S3_J": 107.0,
        "H_high": 280.0, "L_S6_S7": 244.0, "L_S7_S8": 562.0, "L_S8_J": 43.0,
        "H_exit": 280.0, "L_J_S5": 107.0, "bends": 2, "img": "diagram_type_cv2.png"
    },
    "Type O (Down-Firing Exit)": {
        "W": 574.0, "H_low": 178.0, "L_S1_S2": 899.0, "L_S2_S3": 1487.0, "L_S3_J": 189.0,
        "H_high": 334.0, "L_S6_S7": 244.0, "L_S7_S8": 585.0, "L_S8_J": 177.0,
        "H_exit": 355.0, "L_J_S5": 185.0, "bends": 2, "img": "diagram_type_o_down.png"
    },
    "Type A": {
        "W": 574.0, "H_low": 150.0, "L_S1_S2": 524.0, "L_S2_S3": 1435.0, "L_S3_J": 91.0,
        "H_high": 192.0, "L_S6_S7": 359.0, "L_S7_S8": 368.0, "L_S8_J": 74.0,
        "H_exit": 159.0, "L_J_S5": 133.0, "bends": 4, "img": "diagram_type_a.png"
    },
    "Custom Manual Network": {
        "W": 574.0, "H_low": 180.0, "L_S1_S2": 450.0, "L_S2_S3": 1500.0, "L_S3_J": 150.0,
        "H_high": 350.0, "L_S6_S7": 250.0, "L_S7_S8": 450.0, "L_S8_J": 100.0,
        "H_exit": 350.0, "L_J_S5": 250.0, "bends": 2, "img": ""
    }
}

p_data = PRESETS[preset]
len_scale = 25.4 if is_imp else 1.0
vol_scale = 28.3168 if is_imp else 1.0
area_scale = 6.4516 if is_imp else 1.0
len_lbl = "in" if is_imp else "mm"
vol_lbl = "ft³" if is_imp else "L"
area_lbl = "in²" if is_imp else "cm²"

# --- SECTION 1: DRIVER T/S PARAMETERS (4 COLUMNS x 3 ROWS) ---
st.subheader("Driver T/S & Physical Parameters")
d1, d2, d3, d4 = st.columns(4)
with d1:
    Sd_in = st.number_input(f"Sd ({area_lbl})", value=round(1225.0 / area_scale, 2), help="Effective piston radiating area")
    Qms = st.number_input("Qms", value=14.0, help="Mechanical Q factor at Fs")
    Xmax_in = st.number_input(f"Xmax ({len_lbl})", value=round(13.5 / len_scale, 3), help="Maximum one-way linear excursion")
with d2:
    Fs = st.number_input("Fs (Hz)", value=29.5, help="Free-air resonance frequency")
    Qes = st.number_input("Qes", value=0.21, format="%.3f", help="Electrical Q factor at Fs")
    Mms_g = st.number_input("Mms (g, 0=auto)", value=0.0, step=1.0, help="Moving mass including air load. Leave 0 to auto-calculate from Fs and Vas.")
with d3:
    Vas_in = st.number_input(f"Vas ({vol_lbl})", value=round(242.0 / vol_scale, 3), help="Equivalent compliance volume")
    Re = st.number_input("Re (Ω)", value=5.7, help="DC voice coil resistance")
    cutout_in = st.number_input(f"Cutout Dia ({len_lbl})", value=round(424.0 / len_scale, 2), help="Baffle cutout diameter")
with d4:
    Bl = st.number_input("Bl (T·m)", value=35.7, help="Motor force factor")
    Le_mh = st.number_input("Le @ 1kHz (mH)", value=1.461, help="Voice coil inductance")
    depth_in = st.number_input(f"Driver Depth ({len_lbl})", value=round(228.0 / len_scale, 2), help="Total mounting depth of driver")

st.markdown("<hr style='margin: 0.35rem 0 0.45rem 0; border-color: rgba(128,128,128,0.2);'>", unsafe_allow_html=True)

# --- SECTION 2: ENCLOSURE DIMENSIONS & TOPOLOGY DIAGRAM ---
dim_col, diag_col = st.columns([2.2, 1.0])

with dim_col:
    w1, w2, w3 = st.columns([1.2, 1.4, 1.4])
    W_in = w1.number_input(f"W — Internal Width ({len_lbl})", value=round(p_data["W"] / len_scale, 2), help="Internal cabinet width perpendicular to the side-view drawing")
    bend_factor = w2.slider("180° Bend Corner-Cut", 0.0, 0.5, 0.25, 0.05, help="Acoustic path shortening factor at 180° folds (× duct height)")
    loss = w3.number_input("Duct Viscous Loss", value=0.008, format="%.4f", help="Internal duct boundary damping factor")

    st.markdown("<h4>Low Resonator (Blue Path)</h4>", unsafe_allow_html=True)
    l1, l2, l3, l4 = st.columns(4)
    H_low_in = l1.number_input(f"H_low ({len_lbl})", value=round(p_data["H_low"] / len_scale, 2), help="Duct height of the low-tuned resonator")
    L_S1_S2_in = l2.number_input(f"L1 ({len_lbl})", value=round(p_data["L_S1_S2"] / len_scale, 2), help="S1 → S2: Closed end to center of driver cone")
    L_S2_S3_in = l3.number_input(f"L2 ({len_lbl})", value=round(p_data["L_S2_S3"] / len_scale, 2), help="S2 → S3: Centerline path length around the fold(s)")
    L_S3_J_in = l4.number_input(f"L3 ({len_lbl})", value=round(p_data["L_S3_J"] / len_scale, 2), help="S3 → J: Final turn into the merge junction")

    st.markdown("<h4>High Resonator (Orange/Red Chamber)</h4>", unsafe_allow_html=True)
    h1, h2, h3, h4 = st.columns(4)
    H_high_in = h1.number_input(f"H_high ({len_lbl})", value=round(p_data["H_high"] / len_scale, 2), help="Duct height of the high-tuned resonator")
    L_S6_S7_in = h2.number_input(f"H1 ({len_lbl})", value=round(p_data["L_S6_S7"] / len_scale, 2), help="S6 → S7: Rear wall to center of driver magnet")
    L_S7_S8_in = h3.number_input(f"H2 ({len_lbl})", value=round(p_data["L_S7_S8"] / len_scale, 2), help="S7 → S8: Center of driver magnet to throat start")
    L_S8_J_in = h4.number_input(f"H3 ({len_lbl})", value=round(p_data["L_S8_J"] / len_scale, 2), help="S8 → J: Throat length into the merge junction")

    st.markdown("<h4>Shared Exit & Volume Corrections</h4>", unsafe_allow_html=True)
    e1, e2, e3, e4 = st.columns(4)
    H_exit_in = e1.number_input(f"H_exit ({len_lbl})", value=round(p_data["H_exit"] / len_scale, 2), help="Height of the shared exit mouth")
    L_J_S5_in = e2.number_input(f"E1 ({len_lbl})", value=round(p_data["L_J_S5"] / len_scale, 2), help="J → S5: Length of shared exit from junction to mouth")
    v_cone_in = e3.number_input(f"V_cone ({vol_lbl})", value=round(10.0 / vol_scale, 3), help="Air volume inside cone/cutout added to low resonator")
    v_disp_in = e4.number_input(f"V_disp ({vol_lbl})", value=round(14.0 / vol_scale, 3), help="Motor/basket volume subtracted from high resonator")

with diag_col:
    st.subheader("Topology Reference")
    diag_file = p_data["img"]
    if diag_file and os.path.exists(diag_file):
        st.image(diag_file, use_container_width=True)
    else:
        st.info(
            f"**{preset} Diagram**\n\n"
            f"Upload `{diag_file or 'diagram_custom.png'}` to GitHub to display the reference drawing here.\n\n"
            "• **Low:** `H_low`, `L1`, `L2`, `L3`\n"
            "• **High:** `H_high`, `H1`, `H2`, `H3`\n"
            "• **Exit:** `H_exit`, `E1`"
        )

# --- SECTION 2: ENCLOSURE DIMENSIONS & TOPOLOGY DIAGRAM ---
dim_col, diag_col = st.columns([2.2, 1.0])

with dim_col:
    w1, w2, w3 = st.columns([1.2, 1.4, 1.4])
    W_in = w1.number_input(f"Enclosure Internal Width W ({len_lbl})", value=round(p_data["W"] / len_scale, 2))
    bend_factor = w2.slider("180° Bend Corner-Cut Factor", 0.0, 0.5, 0.25, 0.05)
    loss = w3.number_input("Duct Wall/Viscous Loss", value=0.008, format="%.4f")

    st.markdown("<h4>Low Resonator (Blue Path)</h4>", unsafe_allow_html=True)
    l1, l2, l3, l4 = st.columns(4)
    H_low_in = l1.number_input(f"H_low: Duct Height ({len_lbl})", value=round(p_data["H_low"] / len_scale, 2))
    L_S1_S2_in = l2.number_input(f"L1: S1 → S2 ({len_lbl})", value=round(p_data["L_S1_S2"] / len_scale, 2))
    L_S2_S3_in = l3.number_input(f"L2: S2 → S3 ({len_lbl})", value=round(p_data["L_S2_S3"] / len_scale, 2))
    L_S3_J_in = l4.number_input(f"L3: S3 → J ({len_lbl})", value=round(p_data["L_S3_J"] / len_scale, 2))

    st.markdown("<h4>High Resonator (Orange/Red Chamber)</h4>", unsafe_allow_html=True)
    h1, h2, h3, h4 = st.columns(4)
    H_high_in = h1.number_input(f"H_high: Duct Height ({len_lbl})", value=round(p_data["H_high"] / len_scale, 2))
    L_S6_S7_in = h2.number_input(f"H1: S6 → S7 ({len_lbl})", value=round(p_data["L_S6_S7"] / len_scale, 2))
    L_S7_S8_in = h3.number_input(f"H2: S7 → S8 ({len_lbl})", value=round(p_data["L_S7_S8"] / len_scale, 2))
    L_S8_J_in = h4.number_input(f"H3: S8 → J ({len_lbl})", value=round(p_data["L_S8_J"] / len_scale, 2))

    st.markdown("<h4>Shared Exit & Volume Corrections</h4>", unsafe_allow_html=True)
    e1, e2, e3, e4 = st.columns(4)
    H_exit_in = e1.number_input(f"H_exit: Mouth Height ({len_lbl})", value=round(p_data["H_exit"] / len_scale, 2))
    L_J_S5_in = e2.number_input(f"E1: J → S5 Mouth ({len_lbl})", value=round(p_data["L_J_S5"] / len_scale, 2))
    v_cone_in = e3.number_input(f"V_cone: Cone Vol ({vol_lbl})", value=round(10.0 / vol_scale, 3))
    v_disp_in = e4.number_input(f"V_disp: Motor Vol ({vol_lbl})", value=round(14.0 / vol_scale, 3))

with diag_col:
    st.subheader("Topology Reference")
    diag_file = p_data["img"]
    if diag_file and os.path.exists(diag_file):
        st.image(diag_file, use_container_width=True)
    else:
        st.info(
            f"**{preset} Diagram Placeholder**\n\n"
            f"Upload `{diag_file or 'diagram_custom.png'}` to GitHub to display the labeled reference drawing here.\n\n"
            "• **Low:** `H_low`, `L1` (S1→S2), `L2` (S2→S3), `L3` (S3→J)\n"
            "• **High:** `H_high`, `H1` (S6→S7), `H2` (S7→S8), `H3` (S8→J)\n"
            "• **Exit:** `H_exit`, `E1` (J→S5)"
        )
# --- CONVERT INPUTS TO SI UNITS ---
rho, c = 1.204, 343.0
Sd = (Sd_in * area_scale) * 1e-4
Vas = (Vas_in * vol_scale) * 1e-3
Le = Le_mh * 1e-3
Xmax_mm = Xmax_in * len_scale
cutout_m = (cutout_in * len_scale) * 1e-3
depth_m = (depth_in * len_scale) * 1e-3

W = (W_in * len_scale) * 1e-3
H_low = (H_low_in * len_scale) * 1e-3
H_high = (H_high_in * len_scale) * 1e-3
H_exit = (H_exit_in * len_scale) * 1e-3

L_S1_S2 = (L_S1_S2_in * len_scale) * 1e-3
L_S2_S3_eff = max(0.05, ((L_S2_S3_in * len_scale) * 1e-3) - (p_data["bends"] * 0.5 * bend_factor * H_low))
L_S3_J = (L_S3_J_in * len_scale) * 1e-3
L_S6_S7 = (L_S6_S7_in * len_scale) * 1e-3
L_S7_S8 = (L_S7_S8_in * len_scale) * 1e-3
L_S8_J = (L_S8_J_in * len_scale) * 1e-3
L_J_S5 = (L_J_S5_in * len_scale) * 1e-3

v_cone = (v_cone_in * vol_scale) * 1e-3
v_disp = (v_disp_in * vol_scale) * 1e-3

if drive_mode.startswith("1 Watt"):
    V_IN = np.sqrt(Re)
elif drive_mode.startswith("2.83"):
    V_IN = 2.83
else:
    V_IN = custom_v

# --- SOLVER ---
Cms = Vas / (rho * c**2 * Sd**2)
ws = 2 * np.pi * Fs
Mms = (Mms_g * 1e-3) if Mms_g > 0 else (1.0 / (ws**2 * Cms))
Rms = ws * Mms / Qms

def simulate_freq(f):
    w = 2 * np.pi * f
    k = w / c * (1 + loss * (1 - 1j))
    Z0 = rho * c
    A_low = H_low * W
    A_high = H_high * W
    A_exit = H_exit * W

    nodes, ducts = {}, []
    def n(name): return nodes.setdefault(name, len(nodes))
    def duct(a, b, L, A): ducts.append((n(a), n(b), max(L, 0.005), max(A, 1e-4)))

    # Low Resonator
    duct("S1", "S2", L_S1_S2, A_low)
    duct("S2", "S3", L_S2_S3_eff, A_low)
    duct("S3", "J", L_S3_J, A_low)

    # Shared Exit
    duct("J", "S5", L_J_S5, A_exit)

    # High Resonator with driver displacement cut out over cutout radius h
    h = min(cutout_m / 2.0, L_S6_S7 * 0.9, L_S7_S8 * 0.9)
    Ar = max(A_high - v_disp / (2 * h), A_high * 0.25)
    duct("S6", "a", L_S6_S7 - h, A_high)
    duct("a", "S7", h, Ar)
    duct("S7", "b", h, Ar)
    duct("b", "S8", L_S7_S8 - h, A_high)
    duct("S8", "J", L_S8_J, A_high)

    N = len(nodes)
    Y = np.zeros((N, N), dtype=complex)
    for a, b, L, A in ducts:
        g = 1j * k
        Zc = Z0 / A
        y11 = 1.0 / (Zc * np.tanh(g * L))
        y12 = -1.0 / (Zc * np.sinh(g * L))
        Y[a, a] += y11
        Y[b, b] += y11
        Y[a, b] += y12
        Y[b, a] += y12

    # Cone cavity compliance at S2
    Y[nodes["S2"], nodes["S2"]] += 1j * w * v_cone / (rho * c**2)

    # Mouth radiation impedance at S5 (2pi half-space)
    rad_a = np.sqrt(A_exit / np.pi)
    x = 2 * w / c * rad_a
    Zr = Z0 / A_exit * ((1 - 2 * j1(x) / x) + 1j * 2 * struve(1, x) / x)
    m = nodes["S5"]
    Y[m, m] += 1.0 / Zr

    src = np.zeros(N, dtype=complex)
    src[nodes["S2"]] = 1.0
    src[nodes["S7"]] = -1.0
    p = np.linalg.solve(Y, src)

    Za = p[nodes["S2"]] - p[nodes["S7"]]
    Zm = Rms + 1j * w * Mms + 1.0 / (1j * w * Cms) + Sd**2 * Za
    Ze = Re + 1j * w * Le
    Zin = Ze + Bl**2 / Zm
    v = Bl * (V_IN / Zin) / Zm
    U_mouth = v * Sd * p[m] / Zr

    spl = 20 * np.log10(max(rho * f * abs(U_mouth) / 20e-6, 1e-12))
    xpk = np.sqrt(2) * abs(v) / w * 1000.0
    return spl, abs(Zin), np.angle(Zin, deg=True), xpk

freqs = np.arange(15.0, 200.1, 0.25)
res = np.array([simulate_freq(f) for f in freqs])
spl, z_mag, z_ph, x_pk = res[:, 0], res[:, 1], res[:, 2], res[:, 3]

# --- KEY METRICS ---
z_mins = np.where((z_mag[1:-1] < z_mag[:-2]) & (z_mag[1:-1] <= z_mag[2:]))[0] + 1
fb1 = freqs[z_mins[0]] if len(z_mins) > 0 else 0
fb2 = freqs[z_mins[1]] if len(z_mins) > 1 else 0

v_limit = V_IN * Xmax_mm / np.maximum(x_pk, 1e-6)
band_mask = (freqs >= 25) & (freqs <= 120)
min_v_lim = v_limit[band_mask].min()
min_v_freq = freqs[band_mask][v_limit[band_mask].argmin()]

m1, m2, m3, m4 = st.columns(4)
m1.metric("Drive Voltage", f"{V_IN:.2f} Vrms")
m2.metric("Low Tuning (Fb1)", f"{fb1:.1f} Hz")
m3.metric("High Tuning (Fb2)", f"{fb2:.1f} Hz")
m4.metric("Xmax Voltage Limit", f"{min_v_lim:.1f} V @ {min_v_freq:.1f} Hz")

# --- PLOTS ---
fig, ax = plt.subplots(3, 1, figsize=(10, 9), sharex=True)
ax[0].semilogx(freqs, spl, color="#1f77b4", lw=2)
ax[0].set_ylabel(f"SPL (dB @ 1m, 2π, {V_IN:.2f}V)")
ax[0].set_ylim(60, 120)

ax[1].semilogx(freqs, z_mag, color="#d62728", lw=2)
ax[1].set_ylabel("Impedance (Ω)")

ax[2].semilogx(freqs, x_pk, color="#2ca02c", lw=2)
ax[2].set_ylabel("Cone Excursion (mm peak)")
ax[2].set_xlabel("Frequency (Hz)")

for a in ax:
    a.grid(True, which="both", alpha=0.3)
ax[2].set_xticks([15, 20, 30, 40, 50, 60, 80, 100, 150, 200])
ax[2].set_xticklabels([15, 20, 30, 40, 50, 60, 80, 100, 150, 200])
ax[2].set_xlim(15, 200)
plt.tight_layout()
st.pyplot(fig)

# --- EXPORT CSV ---
df = pd.DataFrame({"Hz": freqs, "SPL_dB": spl, "Z_ohm": z_mag, "Z_phase_deg": z_ph, "X_mm_peak": x_pk})
st.download_button("Download Simulation CSV", df.to_csv(index=False), file_name=f"{preset.replace(' ', '_')}_sim.csv", mime="text/csv")
