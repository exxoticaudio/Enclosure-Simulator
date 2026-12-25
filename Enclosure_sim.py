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
   st.markdown("""
    <style>
        .block-container {
            padding-top: 3.4rem;
            padding-bottom: 1.0rem;
        }
        div[data-testid="stVerticalBlock"] > div {
            gap: 0.32rem;
        }
        div[data-testid="stNumberInput"] > div,
        div[data-testid="stNumberInput"] input,
        div[data-testid="stNumberInput"] button,
        div[data-baseweb="select"] > div {
            min-height: 1.75rem !important;
            height: 1.75rem !important;
            padding-top: 0.05rem !important;
            padding-bottom: 0.05rem !important;
            font-size: 0.85rem !important;
        }
        label[data-testid="stWidgetLabel"] p {
            font-size: 0.82rem !important;
            margin-bottom: 0.05rem !important;
        }
        /* Uniform section headers with crisp top separation */
        h3, h4 {
            font-size: 1.02rem !important;
            font-weight: 700 !important;
            color: #4da6ff !important;
            margin-top: 0.55rem !important;
            margin-bottom: 0.15rem !important;
            padding: 0 !important;
        }
        /* Center-align all metric cards */
        div[data-testid="stMetric"] {
            text-align: center;
            background-color: rgba(255, 255, 255, 0.03);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 6px;
            padding: 0.35rem 0.2rem;
        }
        div[data-testid="stMetricLabel"] {
            justify-content: center;
        }
        div[data-testid="stMetricValue"] {
            justify-content: center;
        }
        /* Responsive mobile portrait header */
        .app-header {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 1.1rem;
            margin-bottom: 0.25rem;
            flex-wrap: wrap;
        }
        .app-header img {
            max-height: 92px;
            max-width: 100%;
            width: auto;
        }
        .app-header-text {
            text-align: left;
        }
        @media (max-width: 640px) {
            .app-header {
                flex-direction: column;
                text-align: center;
                gap: 0.35rem;
            }
            .app-header img {
                max-height: 68px;
            }
            .app-header-text {
                text-align: center;
            }
            .app-header-text h1 {
                font-size: 1.55rem !important;
            }
        }
    </style>
""", unsafe_allow_html=True)
    
""", unsafe_allow_html=True)

# --- SIDEBAR: UNITS, ENVIRONMENT, DRIVE & ARRAY ---
st.sidebar.header("1. Global & Drive Settings")
units = st.sidebar.radio("Measurement Units", ["Metric (mm, L, cm²)", "Imperial (in, ft³, in²)"])
is_imp = units.startswith("Imperial")

env_mode = st.sidebar.selectbox(
    "Acoustic Environment",
    [
        "Outdoor / Open Ground",
        "Large Indoor / Wall-Loaded",
        "Home Theater / Corner-Loaded",
        "Car Audio / Small Cabin"
    ],
    help="Adjusts boundary loading and cabin pressurization gain for the target venue."
)

drive_mode = st.sidebar.selectbox(
    "Input Drive Reference",
    ["1 Watt Nominal (sqrt(Re))", "2.83 Vrms Standard", "Custom Wattage & Load", "Custom Voltage (Vrms)"]
)

if drive_mode == "Custom Wattage & Load":
    watts_in = st.sidebar.number_input("Total Amplifier Power (W)", min_value=1.0, value=1000.0, step=50.0)
    z_load_in = st.sidebar.number_input("Final Wired Load Impedance (Ω)", min_value=0.25, value=4.0, step=0.5)
    custom_v = np.sqrt(watts_in * z_load_in)
    st.sidebar.caption(f"Calculated Drive: **{custom_v:.2f} Vrms** ({watts_in/z_load_in:.1f} A)")
elif drive_mode == "Custom Voltage (Vrms)":
    custom_v = st.sidebar.number_input("Custom Voltage (Vrms)", min_value=0.1, value=2.83, step=1.0)
    watts_in = None
    z_load_in = None
else:
    custom_v = 2.83
    watts_in = None
    z_load_in = None

st.sidebar.header("2. Enclosure & Array Setup")
preset = st.sidebar.selectbox(
    "Select Enclosure Topology",
    ["Type O End-Firing", "Type Cv2", "Type O (Down-Firing Exit)", "Type A", "Custom Manual Network"]
)
num_cabs = st.sidebar.number_input("Number of Enclosures (Coupled)", min_value=1, max_value=32, value=1, step=1)
drivers_per_cab = st.sidebar.number_input("Drivers per Enclosure", min_value=1, max_value=4, value=1, step=1)

# --- TOP HEADER: LOGO LEFT OF LARGER TITLE & SUBHEADER ---
logo_file = "Enclosure Simulator Logo.png"
if os.path.exists(logo_file):
    with open(logo_file, "rb") as f:
        logo_b64 = base64.b64encode(f.read()).decode()
    st.markdown(
        f"""
        <div class="app-header">
            <img src="data:image/png;base64,{logo_b64}">
            <div class="app-header-text">
                <h1 style="font-size: 2.15rem; margin: 0; padding: 0; line-height: 1.1;">Enclosure Simulator</h1>
                <div style="font-size: 1.25rem; font-weight: 600; color: #888888; margin-top: 0.15rem;">{preset}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
else:
    st.markdown("<h1 style='text-align: center; font-size: 2.15rem; margin: 0;'>Enclosure Simulator</h1>", unsafe_allow_html=True)
    st.markdown(f"<div style='text-align: center; font-size: 1.25rem; font-weight: 600; color: #888888;'>{preset}</div>", unsafe_allow_html=True)

st.markdown("<hr style='margin: 0.25rem 0 0.45rem 0; border-color: rgba(128,128,128,0.25);'>", unsafe_allow_html=True)
PRESETS = {
    "Type O End-Firing": {
        "W": 574.0, "H_low": 180.0, "L_S1_S2": 458.0, "L_S2_S3": 1544.0, "L_S3_J": 184.0,
        "H_high": 368.0, "L_S6_S7": 288.0, "L_S7_S8": 434.0, "L_S8_J": 90.0,
        "H_exit": 368.0, "L_J_S5": 288.0, "img": "diagram_type_o_end.png"
    },
    "Type Cv2": {
        "W": 574.0, "H_low": 107.0, "L_S1_S2": 540.0, "L_S2_S3": 1739.0, "L_S3_J": 107.0,
        "H_high": 280.0, "L_S6_S7": 244.0, "L_S7_S8": 562.0, "L_S8_J": 43.0,
        "H_exit": 280.0, "L_J_S5": 107.0, "img": "diagram_type_cv2.png"
    },
    "Type O (Down-Firing Exit)": {
        "W": 574.0, "H_low": 178.0, "L_S1_S2": 899.0, "L_S2_S3": 1487.0, "L_S3_J": 189.0,
        "H_high": 334.0, "L_S6_S7": 244.0, "L_S7_S8": 585.0, "L_S8_J": 177.0,
        "H_exit": 355.0, "L_J_S5": 185.0, "img": "diagram_type_o_down.png"
    },
    "Type A": {
        "W": 574.0, "H_low": 150.0, "L_S1_S2": 524.0, "L_S2_S3": 1435.0, "L_S3_J": 91.0,
        "H_high": 192.0, "L_S6_S7": 359.0, "L_S7_S8": 368.0, "L_S8_J": 74.0,
        "H_exit": 159.0, "L_J_S5": 133.0, "img": "diagram_type_a.png"
    },
    "Custom Manual Network": {
        "W": 574.0, "H_low": 180.0, "L_S1_S2": 450.0, "L_S2_S3": 1500.0, "L_S3_J": 150.0,
        "H_high": 350.0, "L_S6_S7": 250.0, "L_S7_S8": 450.0, "L_S8_J": 100.0,
        "H_exit": 350.0, "L_J_S5": 250.0, "img": ""
    }
}

p_data = PRESETS[preset]
len_scale = 25.4 if is_imp else 1.0
vol_scale = 28.3168 if is_imp else 1.0
area_scale = 6.4516 if is_imp else 1.0
len_lbl = "in" if is_imp else "mm"
vol_lbl = "ft³" if is_imp else "L"
area_lbl = "in²" if is_imp else "cm²"

# --- SECTION 1: ESSENTIAL DRIVER & CABINET WIDTH (4 COLUMNS x 2 ROWS) ---
st.subheader("Driver Parameters & Enclosure Width")
d1, d2, d3, d4 = st.columns(4)
with d1:
    Sd_in = st.number_input(f"Sd ({area_lbl})", value=round(1225.0 / area_scale, 2), help="Effective piston radiating area of one driver")
    Qes = st.number_input("Qes", value=0.21, format="%.3f", help="Electrical Q factor at Fs (used to auto-calculate Bl if Bl is omitted)")
with d2:
    Fs = st.number_input("Fs (Hz)", value=29.5, help="Free-air resonance frequency")
    Qms = st.number_input("Qms", value=14.0, help="Mechanical Q factor at Fs")
with d3:
    Vas_in = st.number_input(f"Vas ({vol_lbl})", value=round(242.0 / vol_scale, 3), help="Equivalent compliance volume")
    Re = st.number_input("Re (Ω)", value=5.7, help="DC voice coil resistance")
with d4:
    Xmax_in = st.number_input(f"Xmax ({len_lbl})", value=round(13.5 / len_scale, 3), help="Maximum one-way linear excursion")
    W_in = st.number_input(
        f"W — Internal Width ({len_lbl})",
        value=round(p_data["W"] / len_scale, 2),
        help="Internal enclosure width perpendicular to the Topology Reference side-view drawing"
    )

# --- SECTION 2: ENCLOSURE PATHS & LARGER TOPOLOGY REFERENCE ---
dim_col, diag_col = st.columns([1.55, 1.25])

with dim_col:
    st.markdown("<h4>Low Resonator (Blue Path)</h4>", unsafe_allow_html=True)
    l1, l2, l3, l4 = st.columns(4)
    H_low_in = l1.number_input(f"H_low ({len_lbl})", value=round(p_data["H_low"] / len_scale, 2), help="Duct height of the low-tuned resonator")
    L_S1_S2_in = l2.number_input(f"L1 ({len_lbl})", value=round(p_data["L_S1_S2"] / len_scale, 2), help="S1 → S2: Closed end to center of driver cone")
    L_S2_S3_in = l3.number_input(f"L2 ({len_lbl})", value=round(p_data["L_S2_S3"] / len_scale, 2), help="S2 → S3: Centerline path length around the fold(s)")
    L_S3_J_in = l4.number_input(f"L3 ({len_lbl})", value=round(p_data["L_S3_J"] / len_scale, 2), help="S3 → J: Final turn into the merge junction")

    st.markdown("<h4>High Resonator (Orange Path)</h4>", unsafe_allow_html=True)
    h1, h2, h3, h4 = st.columns(4)
    H_high_in = h1.number_input(f"H_high ({len_lbl})", value=round(p_data["H_high"] / len_scale, 2), help="Duct height of the high-tuned resonator")
    L_S6_S7_in = h2.number_input(f"H1 ({len_lbl})", value=round(p_data["L_S6_S7"] / len_scale, 2), help="S6 → S7: Rear wall to center of driver magnet")
    L_S7_S8_in = h3.number_input(f"H2 ({len_lbl})", value=round(p_data["L_S7_S8"] / len_scale, 2), help="S7 → S8: Center of driver magnet to throat start")
    L_S8_J_in = h4.number_input(f"H3 ({len_lbl})", value=round(p_data["L_S8_J"] / len_scale, 2), help="S8 → J: Throat length into the merge junction")

    st.markdown("<h4>Shared Exit</h4>", unsafe_allow_html=True)
    e1, e2, _, _ = st.columns(4)
    H_exit_in = e1.number_input(f"H_exit ({len_lbl})", value=round(p_data["H_exit"] / len_scale, 2), help="Height of the shared exit mouth")
    L_J_S5_in = e2.number_input(f"E1 ({len_lbl})", value=round(p_data["L_J_S5"] / len_scale, 2), help="J → S5: Length of shared exit from junction to mouth")

    st.markdown("<div style='margin-top: 0.45rem;'></div>", unsafe_allow_html=True)
    with st.expander("Advanced Driver & Volume Options (Bl, Le, Mms, Displacements)"):
        a1, a2, a3, a4 = st.columns(4)
        Bl_in = a1.number_input("Bl (T·m, 0=auto)", value=35.7, help="Motor force factor. Leave 0 to auto-calculate from Qes, Re, Fs, and Vas.")
        Mms_g = a1.number_input("Mms (g, 0=auto)", value=0.0, step=1.0, help="Moving mass (g). Enter manually if Qes is unavailable, or leave 0 to derive from Fs & Vas.")
        Le_mh = a2.number_input("Le @ 1kHz (mH, 0=omit)", value=1.461, help="Voice coil inductance.")
        lossy_le_override = a2.selectbox(
            "Lossy Le Mode",
            ["Auto (Le > ⅔ Re)", "Force On", "Force Off"],
            help="Semi-inductive voice coil damping model. Auto enables when Le > (2/3) * Re."
        )
        cutout_in = a3.number_input(f"Cutout Dia ({len_lbl}, 0=auto)", value=round(424.0 / len_scale, 2), help="Baffle cutout diameter (auto-estimated from Sd if 0)")
        v_cone_in = a3.number_input(f"V_cone ({vol_lbl}, 0=auto)", value=0.0, step=0.1, help="Cone cavity volume added to low resonator (auto-estimated from Sd if 0)")
        v_disp_in = a4.number_input(f"V_disp ({vol_lbl}, 0=auto)", value=0.0, step=0.1, help="Motor/basket volume subtracted from high resonator (auto-estimated from Sd if 0)")

with diag_col:
    st.markdown("<div style='margin-top: 0.45rem;'></div>", unsafe_allow_html=True)
    st.subheader("Topology Reference (Side View)")
    diag_file = p_data["img"]
    if diag_file and os.path.exists(diag_file):
        st.image(diag_file, use_container_width=True)
    else:
        st.info(
            f"**{preset} Side View**\n\n"
            f"Upload `{diag_file or 'diagram_custom.png'}` to GitHub to display the reference drawing here.\n\n"
            "• **Low:** `H_low`, `L1`, `L2`, `L3`\n"
            "• **High:** `H_high`, `H1`, `H2`, `H3`\n"
            "• **Exit:** `H_exit`, `E1`"
        )


with diag_col:
    st.subheader("Topology Reference (Side View)")
    diag_file = p_data["img"]
    if diag_file and os.path.exists(diag_file):
        st.image(diag_file, use_container_width=True)
    else:
        st.info(
            f"**{preset} Side View**\n\n"
            f"Upload `{diag_file or 'diagram_custom.png'}` to GitHub to display the reference drawing here.\n\n"
            "• **Low:** `H_low`, `L1`, `L2`, `L3`\n"
            "• **High:** `H_high`, `H1`, `H2`, `H3`\n"
            "• **Exit:** `H_exit`, `E1`"
        )
        
# --- CONVERT INPUTS TO SI UNITS & AUTO-DERIVE MISSING SPECS ---
rho, c = 1.204, 343.0
Sd_single = (Sd_in * area_scale) * 1e-4
Vas_single = (Vas_in * vol_scale) * 1e-3
Le = Le_mh * 1e-3
Xmax_mm = Xmax_in * len_scale

cutout_m = ((cutout_in * len_scale) * 1e-3) if cutout_in > 0 else (2.0 * np.sqrt(Sd_single / np.pi) * 1.08)
v_cone_single = ((v_cone_in * vol_scale) * 1e-3) if v_cone_in > 0 else (0.082 * Sd_single)
v_disp_single = ((v_disp_in * vol_scale) * 1e-3) if v_disp_in > 0 else (0.115 * Sd_single)

Sd = Sd_single * drivers_per_cab
Vas = Vas_single * drivers_per_cab
v_cone = v_cone_single * drivers_per_cab
v_disp = v_disp_single * drivers_per_cab

W = (W_in * len_scale) * 1e-3
H_low = (H_low_in * len_scale) * 1e-3
H_high = (H_high_in * len_scale) * 1e-3
H_exit = (H_exit_in * len_scale) * 1e-3

L_S1_S2 = (L_S1_S2_in * len_scale) * 1e-3
L_S2_S3 = (L_S2_S3_in * len_scale) * 1e-3
L_S3_J = (L_S3_J_in * len_scale) * 1e-3
L_S6_S7 = (L_S6_S7_in * len_scale) * 1e-3
L_S7_S8 = (L_S7_S8_in * len_scale) * 1e-3
L_S8_J = (L_S8_J_in * len_scale) * 1e-3
L_J_S5 = (L_J_S5_in * len_scale) * 1e-3

Cms_single = Vas_single / (rho * c**2 * Sd_single**2)
ws = 2 * np.pi * Fs
Mms_single = (Mms_g * 1e-3) if Mms_g > 0 else (1.0 / (ws**2 * Cms_single))
Rms_single = ws * Mms_single / Qms

if Bl_in > 0:
    Bl_single = Bl_in
elif Qes > 0:
    Bl_single = np.sqrt(ws * Mms_single * Re / Qes)
else:
    Bl_single = 20.0

Cms = Cms_single / drivers_per_cab
Mms = Mms_single * drivers_per_cab
Rms = Rms_single * drivers_per_cab
Bl = Bl_single * drivers_per_cab
Re_cab = Re * drivers_per_cab
Le_cab = Le * drivers_per_cab

if lossy_le_override == "Force On":
    lossy_le_active = (Le_mh > 0)
elif lossy_le_override == "Force Off":
    lossy_le_active = False
else:
    lossy_le_active = (Le_mh > 0) and (Le_mh > (2.0 / 3.0) * Re)

if drive_mode.startswith("1 Watt"):
    V_CAB = np.sqrt(Re_cab)
elif drive_mode.startswith("2.83"):
    V_CAB = 2.83
elif drive_mode == "Custom Wattage & Load":
    watts_per_cab = watts_in / num_cabs
    V_CAB = np.sqrt(watts_per_cab * Re_cab)
else:
    V_CAB = custom_v

# --- BOUNDARY & ENVIRONMENT LOADING FACTORS ---
# env_mult: acoustic pressure multiplier relative to 2pi half-space (1x = 2pi, 2x = 1pi, 4x = 0.5pi)
if env_mode == "Outdoor / Open Ground":
    env_mult = 1.0
    cabin_gain = False
elif env_mode == "Large Indoor / Wall-Loaded":
    env_mult = 2.0
    cabin_gain = False
elif env_mode == "Home Theater / Corner-Loaded":
    env_mult = 4.0
    cabin_gain = False
else:  # Car Audio / Small Cabin
    env_mult = 4.0
    cabin_gain = True

# --- SOLVER ---
loss = 0.008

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

    duct("S1", "S2", L_S1_S2, A_low)
    duct("S2", "S3", L_S2_S3, A_low)
    duct("S3", "J", L_S3_J, A_low)
    duct("J", "S5", L_J_S5, A_exit)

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

    Y[nodes["S2"], nodes["S2"]] += 1j * w * v_cone / (rho * c**2)

    A_total_mouth = A_exit * num_cabs
    rad_a = np.sqrt(A_total_mouth / np.pi)
    x = 2 * w / c * rad_a
    Zr_total = (Z0 / A_total_mouth * ((1 - 2 * j1(x) / x) + 1j * 2 * struve(1, x) / x)) * env_mult
    Zr_cab = Zr_total * num_cabs
    m = nodes["S5"]
    Y[m, m] += 1.0 / Zr_cab

    src = np.zeros(N, dtype=complex)
    src[nodes["S2"]] = 1.0
    src[nodes["S7"]] = -1.0
    p = np.linalg.solve(Y, src)

    Za = p[nodes["S2"]] - p[nodes["S7"]]
    Zm = Rms + 1j * w * Mms + 1.0 / (1j * w * Cms) + Sd**2 * Za

    if Le_cab <= 0:
        Ze = Re_cab + 0j
    elif lossy_le_active:
        w_ref = 2 * np.pi * 1000.0
        Ze = Re_cab + Le_cab * (w_ref**0.3) * ((1j * w)**0.7)
    else:
        Ze = Re_cab + 1j * w * Le_cab

    Zin = Ze + Bl**2 / Zm
    v = Bl * (V_CAB / Zin) / Zm
    U_mouth_total = (v * Sd * p[m] / Zr_cab) * num_cabs

    spl = 20 * np.log10(max(env_mult * rho * f * abs(U_mouth_total) / 20e-6, 1e-12))
    if cabin_gain and f < 55.0:
        spl += 12.0 * np.log2(55.0 / f)

    xpk = np.sqrt(2) * abs(v) / w * 1000.0
    return spl, abs(Zin) / num_cabs, np.angle(Zin, deg=True), xpk

freqs = np.arange(15.0, 200.1, 0.25)
res = np.array([simulate_freq(f) for f in freqs])
spl, z_mag, z_ph, x_pk = res[:, 0], res[:, 1], res[:, 2], res[:, 3]

# --- KEY METRICS ---
z_mins = np.where((z_mag[1:-1] < z_mag[:-2]) & (z_mag[1:-1] <= z_mag[2:]))[0] + 1
fb1 = freqs[z_mins[0]] if len(z_mins) > 0 else 0
fb2 = freqs[z_mins[1]] if len(z_mins) > 1 else 0

v_limit = V_CAB * Xmax_mm / np.maximum(x_pk, 1e-6)
band_mask = (freqs >= 25) & (freqs <= 120)
min_v_lim = v_limit[band_mask].min()
min_v_freq = freqs[band_mask][v_limit[band_mask].argmin()]

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Per-Cab Drive", f"{V_CAB:.2f} Vrms")
m2.metric("Low Tuning (Fb1)", f"{fb1:.1f} Hz")
m3.metric("High Tuning (Fb2)", f"{fb2:.1f} Hz")
m4.metric("Xmax Voltage Limit", f"{min_v_lim:.1f} V @ {min_v_freq:.1f} Hz")
m5.metric("Lossy Le Mode", "Active" if lossy_le_active else ("Standard" if Le_mh > 0 else "Omitted"))

# --- DARK-THEME AUTO-SCALING PLOTS WITH FINE GRID LINES ---
y_top = max(125.0, float(np.ceil((np.max(spl) + 8.0) / 5.0) * 5.0))
y_bot = y_top - 60.0

fig, ax = plt.subplots(3, 1, figsize=(10, 9), sharex=True, facecolor="#0e1117")
for a in ax:
    a.set_facecolor("#161b22")
    a.tick_params(colors="#d0d7de", which="both")
    a.yaxis.label.set_color("#e6edf3")
    a.xaxis.label.set_color("#e6edf3")
    for spine in a.spines.values():
        spine.set_color("#30363d")

ax[0].semilogx(freqs, spl, color="#38bdf8", lw=2.3)
ax[0].set_ylabel(f"SPL (dB @ 1m, {num_cabs}× Cab)")
ax[0].set_ylim(y_bot, y_top)
ax[0].set_yticks(np.arange(y_bot, y_top + 1, 5))
ax[0].set_yticks(np.arange(y_bot, y_top + 1, 2.5), minor=True)

ax[1].semilogx(freqs, z_mag, color="#f87171", lw=2.1)
ax[1].set_ylabel("System Impedance (Ω)")

ax[2].semilogx(freqs, x_pk, color="#4ade80", lw=2.1)
ax[2].axhline(Xmax_mm, color="#fb923c", ls="--", lw=1.3, label=f"Xmax ({Xmax_mm:.1f} mm)")
leg = ax[2].legend(loc="upper right", facecolor="#161b22", edgecolor="#30363d")
for text in leg.get_texts():
    text.set_color("#e6edf3")
ax[2].set_ylabel("Cone Excursion (mm peak)")
ax[2].set_xlabel("Frequency (Hz)")

for a in ax:
    a.minorticks_on()
    a.grid(True, which="major", color="#8b949e", linestyle="-", linewidth=0.6, alpha=0.35)
    a.grid(True, which="minor", color="#8b949e", linestyle=":", linewidth=0.45, alpha=0.20)

ax[2].set_xticks([15, 20, 30, 40, 50, 60, 80, 100, 150, 200])
ax[2].set_xticklabels([15, 20, 30, 40, 50, 60, 80, 100, 150, 200])
ax[2].set_xlim(15, 200)
plt.tight_layout()
st.pyplot(fig)


# --- EXPORT CSV ---
df = pd.DataFrame({"Hz": freqs, "SPL_dB": spl, "Z_ohm": z_mag, "Z_phase_deg": z_ph, "X_mm_peak": x_pk})
st.download_button("Download Simulation CSV", df.to_csv(index=False), file_name=f"{preset.replace(' ', '_')}_sim.csv", mime="text/csv")
