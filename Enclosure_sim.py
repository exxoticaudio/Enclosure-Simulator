import os
import base64
import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from scipy.special import j1, struve

st.set_page_config(
    page_title="Enclosure Simulator",
    page_icon="Enclosure Simulator Logo.png" if os.path.exists("Enclosure Simulator Logo.png") else None,
    layout="wide"
)

# --- CLEAN COMPACT STYLING ---
st.markdown("""
    <style>
        .block-container {
            padding-top: 3.4rem;
            padding-bottom: 1.0rem;
        }
        div[data-testid="stVerticalBlock"] > div {
            gap: 0.30rem;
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
        h3, h4 {
            font-size: 1.02rem !important;
            font-weight: 700 !important;
            color: #4da6ff !important;
            margin-top: 0.50rem !important;
            margin-bottom: 0.15rem !important;
            padding: 0 !important;
        }
        div[data-testid="stMetric"] {
            text-align: center;
            background-color: rgba(255, 255, 255, 0.03);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 6px;
            padding: 0.35rem 0.2rem;
        }
        div[data-testid="stMetricLabel"],
        div[data-testid="stMetricValue"] {
            justify-content: center;
        }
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

# --- SIDEBAR: UNITS, ENVIRONMENT, DRIVE & ARRAY ---
st.sidebar.header("1. Global & Drive Settings")
units = st.sidebar.radio("Enclosure Units", ["Metric (mm, L)", "Imperial (in, ft³)"])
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
    watts_in, z_load_in = None, None
else:
    custom_v = 2.83
    watts_in, z_load_in = None, None

st.sidebar.header("2. Enclosure & Array Setup")
preset = st.sidebar.selectbox(
    "Select Enclosure Topology",
    ["Bass Reflex (Ported)", "Sealed", "Type O End-Firing", "Type C", "Type O (Standard)", "Type A"]
)
num_cabs = st.sidebar.number_input("Number of Enclosures (Coupled)", min_value=1, max_value=32, value=1, step=1)
drivers_per_cab = st.sidebar.number_input("Drivers per Enclosure", min_value=1, max_value=4, value=1, step=1)

# --- TOP HEADER: RESPONSIVE LOGO & TITLES ---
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
    "Type C": {
        "W": 574.0, "H_low": 107.0, "L_S1_S2": 540.0, "L_S2_S3": 1739.0, "L_S3_J": 107.0,
        "H_high": 280.0, "L_S6_S7": 244.0, "L_S7_S8": 562.0, "L_S8_J": 43.0,
        "H_exit": 280.0, "L_J_S5": 107.0, "img": "diagram_type_cv2.png"
    },
    "Type O (Standard)": {
        "W": 574.0, "H_low": 178.0, "L_S1_S2": 899.0, "L_S2_S3": 1487.0, "L_S3_J": 189.0,
        "H_high": 334.0, "L_S6_S7": 244.0, "L_S7_S8": 585.0, "L_S8_J": 177.0,
        "H_exit": 355.0, "L_J_S5": 185.0, "img": "diagram_type_o_down.png"
    },
    "Type A": {
        "W": 574.0, "H_low": 150.0, "L_S1_S2": 524.0, "L_S2_S3": 1435.0, "L_S3_J": 91.0,
        "H_high": 192.0, "L_S6_S7": 359.0, "L_S7_S8": 368.0, "L_S8_J": 74.0,
        "H_exit": 159.0, "L_J_S5": 133.0, "img": "diagram_type_a.png"
    }
}

is_paraflex = preset in PRESETS
p_data = PRESETS[preset] if is_paraflex else PRESETS["Type O End-Firing"]

len_scale = 25.4 if is_imp else 1.0
vol_scale = 28.3168 if is_imp else 1.0
len_lbl = "in" if is_imp else "mm"
vol_lbl = "ft³" if is_imp else "L"

def draw_box_blueprint(W_mm, H_mm, D_mm, t_mm, cutout_mm, is_ported, port_style, num_ports, p_dia_mm, p_w_mm, p_h_mm, p_len_mm, fill_pct=0):
    fig_bp, (ax_f, ax_s) = plt.subplots(1, 2, figsize=(5.4, 3.3), facecolor="#0e1117")
    for ax in (ax_f, ax_s):
        ax.set_facecolor("#161b22")
        ax.set_aspect("equal")
        ax.axis("off")

    Wo, Ho, Do = W_mm + 2 * t_mm, H_mm + 2 * t_mm, D_mm + 2 * t_mm

    # Front View
    ax_f.add_patch(patches.Rectangle((0, 0), Wo, Ho, lw=1.5, ec="#94a3b8", fc="#1e293b"))
    ax_f.add_patch(patches.Rectangle((t_mm, t_mm), W_mm, H_mm, lw=1.0, ec="#475569", ls="--", fc="none"))

    r_drv = min(cutout_mm / 2.0, W_mm * 0.44, H_mm * 0.36)
    drv_y = t_mm + H_mm * 0.62 if is_ported else t_mm + H_mm * 0.50
    if drivers_per_cab == 1:
        ax_f.add_patch(patches.Circle((Wo / 2.0, drv_y), r_drv, lw=1.8, ec="#38bdf8", fc="#0f172a"))
    else:
        xs = np.linspace(t_mm + r_drv * 1.15, Wo - t_mm - r_drv * 1.15, min(drivers_per_cab, 2))
        for cx in xs:
            ax_f.add_patch(patches.Circle((cx, drv_y), r_drv * 0.78, lw=1.6, ec="#38bdf8", fc="#0f172a"))

    if is_ported:
        if "Slot" in port_style:
            pw_draw = W_mm if "3 Shared" in port_style else min(p_w_mm, W_mm)
            px = t_mm + (W_mm - pw_draw) / 2.0
            py = t_mm if ("1 Shared" in port_style or "3 Shared" in port_style) else (t_mm + H_mm * 0.10)
            ax_f.add_patch(patches.Rectangle((px, py), pw_draw, min(p_h_mm, H_mm * 0.4), lw=1.6, ec="#fb923c", fc="#431407"))
        else:
            pr = min(p_dia_mm / 2.0, W_mm * 0.22)
            pxs = np.linspace(t_mm + pr * 1.5, Wo - t_mm - pr * 1.5, num_ports) if num_ports > 1 else [Wo / 2.0]
            for px in pxs:
                ax_f.add_patch(patches.Circle((px, t_mm + H_mm * 0.18), pr, lw=1.6, ec="#fb923c", fc="#431407"))
                if "Aero" in port_style:
                    ax_f.add_patch(patches.Circle((px, t_mm + H_mm * 0.18), pr * 1.25, lw=0.9, ec="#fdba74", ls=":", fc="none"))

    ax_f.set_xlim(-Wo * 0.08, Wo * 1.08)
    ax_f.set_ylim(-Ho * 0.14, Ho * 1.12)
    ax_f.set_title("Front View", color="#e6edf3", fontsize=9, pad=2)
    ax_f.text(Wo / 2.0, -Ho * 0.09, f"W: {W_in:.1f}{len_lbl}  H: {H_box_in:.1f}{len_lbl}", color="#94a3b8", fontsize=7.5, ha="center")

    # Side Cutaway View
    ax_s.add_patch(patches.Rectangle((0, 0), Do, Ho, lw=1.5, ec="#94a3b8", fc="#1e293b"))
    ax_s.add_patch(patches.Rectangle((t_mm, t_mm), D_mm, H_mm, lw=1.0, ec="#475569", fc="#0f172a"))

    # Draw Polyfill Stuffing Zone for Sealed Enclosures
    if not is_ported and fill_pct > 0:
        stuff_depth = D_mm * (0.25 + 0.55 * (fill_pct / 100.0))
        stuff_x = t_mm + D_mm - stuff_depth
        ax_s.add_patch(
            patches.Rectangle((stuff_x, t_mm + 4), stuff_depth - 4, H_mm - 8, lw=1.0, ec="#a78bfa", fc="#4c1d95", alpha=0.35, hatch="...")
        )
        ax_s.text(stuff_x + stuff_depth / 2.0, t_mm + H_mm * 0.5, f"Polyfill\n({fill_pct}%)", color="#ddd6fe", fontsize=7.5, ha="center", va="center")

    if is_ported:
        ph_draw = min(p_h_mm if "Slot" in port_style else p_dia_mm, H_mm * 0.4)
        py_s = t_mm if ("Slot" in port_style and ("1 Shared" in port_style or "3 Shared" in port_style)) else (t_mm + H_mm * 0.12)
        straight_len = min(p_len_mm, D_mm * 0.88)
        ax_s.add_patch(patches.Rectangle((0, py_s), straight_len, ph_draw, lw=1.5, ec="#fb923c", fc="#431407"))
        if p_len_mm > D_mm * 0.88:
            rem_len = min(p_len_mm - straight_len, H_mm * 0.55)
            ax_s.add_patch(patches.Rectangle((straight_len - ph_draw, py_s + ph_draw), ph_draw, rem_len, lw=1.5, ec="#fb923c", fc="#431407"))

    ax_s.set_xlim(-Do * 0.08, Do * 1.08)
    ax_s.set_ylim(-Ho * 0.14, Ho * 1.12)
    ax_s.set_title("Side Cutaway", color="#e6edf3", fontsize=9, pad=2)
    ax_s.text(Do / 2.0, -Ho * 0.09, f"D: {D_box_in:.1f}{len_lbl} (t={t_box_in:.2f}{len_lbl})", color="#94a3b8", fontsize=7.5, ha="center")

    plt.tight_layout(pad=0.3)
    return fig_bp

def draw_paraflex_o_end_blueprint(L_ext, H_ext, t, H_low, H_high, drv_x, tap_e1, cutout_mm):
    fig_pf, ax = plt.subplots(figsize=(5.4, 3.3), facecolor="#0e1117")
    ax.set_facecolor("#161b22")
    ax.set_aspect("equal")
    ax.axis("off")

    # Outer cabinet walls
    ax.add_patch(patches.Rectangle((0, 0), L_ext, H_ext, lw=1.6, ec="#94a3b8", fc="#1e293b"))
    # High resonator (bottom orange chamber)
    ax.add_patch(patches.Rectangle((t, t), L_ext - t, H_high, lw=1.0, ec="#fb923c", fc="#431407", alpha=0.55))
    # Horizontal baffle separating high and low chambers
    baffle_y = t + H_high
    baffle_len = max(100.0, L_ext - t - tap_e1)
    ax.add_patch(patches.Rectangle((t, baffle_y), baffle_len, t, lw=1.0, ec="#94a3b8", fc="#334155"))
    # Low resonator lower leg & upper leg (blue path)
    y_low1 = baffle_y + t
    ax.add_patch(patches.Rectangle((t, y_low1), L_ext - 2 * t, H_low, lw=1.0, ec="#38bdf8", fc="#0c4a6e", alpha=0.55))
    mid_div_y = y_low1 + H_low
    mid_div_len = max(100.0, L_ext - 3 * t - H_low)
    ax.add_patch(patches.Rectangle((t + H_low, mid_div_y), mid_div_len, t, lw=1.0, ec="#94a3b8", fc="#334155"))
    y_low2 = mid_div_y + t
    ax.add_patch(patches.Rectangle((t, y_low2), L_ext - 2 * t, H_low, lw=1.0, ec="#38bdf8", fc="#0c4a6e", alpha=0.55))

    # Driver position on baffle
    drv_cx = np.clip(t + drv_x, t + cutout_mm * 0.4, L_ext - tap_e1 - cutout_mm * 0.4)
    ax.add_patch(patches.Rectangle((drv_cx - cutout_mm / 2.0, baffle_y - 4), cutout_mm, t + 8, lw=1.5, ec="#38bdf8", fc="#0f172a"))
    ax.text(drv_cx, baffle_y + t / 2.0, "Driver", color="#e0f2fe", fontsize=7.5, ha="center", va="center", fontweight="bold")

    # Tap junction J marker
    j_x = L_ext - tap_e1
    ax.axvline(j_x, ymin=0.12, ymax=0.88, color="#fbbf24", ls=":", lw=1.2)
    ax.text(j_x, t + H_high * 0.5, "J", color="#fbbf24", fontsize=8.5, fontweight="bold", ha="right", va="center")
    ax.text(L_ext - tap_e1 / 2.0, t + H_high * 0.15, "Exit (S5)", color="#fdba74", fontsize=7.5, ha="center")

    ax.set_xlim(-L_ext * 0.05, L_ext * 1.05)
    ax.set_ylim(-H_ext * 0.12, H_ext * 1.08)
    ax.set_title("Live Type O End-Firing Cutaway", color="#e6edf3", fontsize=9, pad=2)
    ax.text(L_ext / 2.0, -H_ext * 0.08, f"Ext: {L_ext/len_scale:.1f} × {H_ext/len_scale:.1f} {len_lbl}  (t={t/len_scale:.2f}{len_lbl})", color="#94a3b8", fontsize=7.5, ha="center")
    plt.tight_layout(pad=0.3)
    return fig_pf
# --- SECTION 1: DRIVER PARAMETERS WITH INDEPENDENT UNIT TOGGLE ---
drv_hdr, drv_unit_col = st.columns([3.0, 1.2])
with drv_hdr:
    st.subheader("Driver Parameters")
with drv_unit_col:
    drv_units = st.radio(
        "Driver Spec Units",
        ["Metric (cm², L, mm)", "Imperial (in², ft³, in)"],
        horizontal=True,
        label_visibility="collapsed",
        help="Toggle units specifically for Driver T/S parameters (Sd, Vas, Xmax)"
    )

drv_is_imp = drv_units.startswith("Imperial")
d_len_scale = 25.4 if drv_is_imp else 1.0
d_vol_scale = 28.3168 if drv_is_imp else 1.0
d_area_scale = 6.4516 if drv_is_imp else 1.0
d_len_lbl = "in" if drv_is_imp else "mm"
d_vol_lbl = "ft³" if drv_is_imp else "L"
d_area_lbl = "in²" if drv_is_imp else "cm²"

d1, d2, d3, d4 = st.columns(4)
with d1:
    Sd_in = st.number_input(f"Sd ({d_area_lbl})", value=round(1225.0 / d_area_scale, 2), help="Effective piston radiating area of one driver")
    Qes = st.number_input(
        "Qes", value=0.21, format="%.3f",
        help="Electrical Q factor at Fs. If Qes is unavailable, set to 0 and enter Mms manually in Advanced Options."
    )
with d2:
    Fs = st.number_input("Fs (Hz)", value=29.5, help="Free-air resonance frequency")
    Qms = st.number_input("Qms", value=14.0, help="Mechanical Q factor at Fs")
with d3:
    Vas_in = st.number_input(f"Vas ({d_vol_lbl})", value=round(242.0 / d_vol_scale, 3), help="Equivalent compliance volume")
    Re = st.number_input("Re (Ω)", value=5.7, help="DC voice coil resistance")
with d4:
    Xmax_in = st.number_input(f"Xmax ({d_len_lbl})", value=round(13.5 / d_len_scale, 3), help="Maximum one-way linear excursion")
    t_box_in = st.number_input(f"Panel Thickness ({len_lbl})", value=round(18.0 / len_scale, 2), help="Cabinet wall thickness (updates with Enclosure Units)")

# --- SECTION 2: ENCLOSURE DIMENSIONS & LIVE BLUEPRINT / REFERENCE ---
dim_col, diag_col = st.columns([1.55, 1.25])

with dim_col:
    if is_paraflex:
        if preset == "Type O End-Firing":
            pf_input_mode = st.radio(
                "Dimension Entry Mode",
                ["Parametric External Box (Auto-Pathlengths)", "Manual Pathlengths (L1–L3, H1–H3)"],
                horizontal=True
            )
        else:
            pf_input_mode = "Manual Pathlengths (L1–L3, H1–H3)"

        if pf_input_mode.startswith("Parametric"):
            st.markdown("<h4>External Cabinet & Duct Sizes</h4>", unsafe_allow_html=True)
            p_r1_1, p_r1_2, p_r1_3, p_r1_4 = st.columns(4)
            W_in = p_r1_1.number_input(f"Internal Width W ({len_lbl})", value=round(574.0 / len_scale, 2), help="Internal enclosure width perpendicular to the side-view blueprint")
            L_ext_in = p_r1_2.number_input(f"External Length ({len_lbl})", value=round(1118.0 / len_scale, 2), help="Overall front-to-back external cabinet length")
            H_ext_in = p_r1_3.number_input(f"External Height ({len_lbl})", value=round(782.0 / len_scale, 2), help="Overall top-to-bottom external cabinet height")
            H_low_in = p_r1_4.number_input(f"H_low Duct ({len_lbl})", value=round(180.0 / len_scale, 2), help="Duct height of the low-tuned blue resonator")

            st.markdown("<h4>Driver Offset & Tap Junction (J)</h4>", unsafe_allow_html=True)
            p_r2_1, p_r2_2, p_r2_3, _ = st.columns(4)
            drv_offset_in = p_r2_1.number_input(f"Driver Offset ({len_lbl})", value=round(288.0 / len_scale, 2), help="Distance from inner rear wall (S6) to center of driver")
            tap_e1_in = p_r2_2.number_input(f"Tap / Exit E1 ({len_lbl})", value=round(288.0 / len_scale, 2), help="Distance from open mouth (S5) back to tap junction J")
            H_high_auto_mm = max(50.0, (H_ext_in * len_scale) - 4.0 * (t_box_in * len_scale) - 2.0 * (H_low_in * len_scale))
            p_r2_3.metric("Derived H_high", f"{H_high_auto_mm / len_scale:.1f} {len_lbl}")

            # Auto-derive internal segment pathlengths from external geometry
            t_mm = t_box_in * len_scale
            L_ext_mm = L_ext_in * len_scale
            H_ext_mm = H_ext_in * len_scale
            H_low_mm = H_low_in * len_scale
            H_high_mm = H_high_auto_mm
            H_exit_mm = H_high_mm
            drv_mm = drv_offset_in * len_scale
            e1_mm = tap_e1_in * len_scale

            L_S1_S2_mm = max(50.0, (L_ext_mm - 2 * t_mm) - drv_mm + 0.5 * H_low_mm)
            L_S2_S3_mm = max(100.0, drv_mm + (L_ext_mm - 2 * t_mm - H_low_mm) + 2.0 * (H_low_mm + t_mm))
            L_S3_J_mm = max(40.0, H_low_mm + t_mm)
            L_S6_S7_mm = max(50.0, drv_mm)
            L_S7_S8_mm = max(50.0, (L_ext_mm - t_mm) - drv_mm - e1_mm - 90.0)
            L_S8_J_mm = 90.0
            L_J_S5_mm = max(50.0, e1_mm)

            H_high_in = H_high_mm / len_scale
            H_exit_in = H_exit_mm / len_scale
            L_S1_S2_in = L_S1_S2_mm / len_scale
            L_S2_S3_in = L_S2_S3_mm / len_scale
            L_S3_J_in = L_S3_J_mm / len_scale
            L_S6_S7_in = L_S6_S7_mm / len_scale
            L_S7_S8_in = L_S7_S8_mm / len_scale
            L_S8_J_in = L_S8_J_mm / len_scale
            L_J_S5_in = L_J_S5_mm / len_scale
        else:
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

            st.markdown("<h4>Shared Exit & Width</h4>", unsafe_allow_html=True)
            e1, e2, e3, _ = st.columns(4)
            H_exit_in = e1.number_input(f"H_exit ({len_lbl})", value=round(p_data["H_exit"] / len_scale, 2), help="Height of the shared exit mouth")
            L_J_S5_in = e2.number_input(f"E1 ({len_lbl})", value=round(p_data["L_J_S5"] / len_scale, 2), help="J → S5: Length of shared exit from junction to mouth")
            W_in = e3.number_input(f"W — Width ({len_lbl})", value=round(p_data["W"] / len_scale, 2), help="Internal enclosure width perpendicular to the side-view drawing")
    else:
        st.markdown("<h4>Internal Enclosure Dimensions</h4>", unsafe_allow_html=True)
        b1, b2, b3, b4 = st.columns(4)
        W_in = b1.number_input(f"Internal Width W ({len_lbl})", value=round(574.0 / len_scale, 2), help="Internal cabinet width")
        H_box_in = b2.number_input(f"Internal Height H ({len_lbl})", value=round(550.0 / len_scale, 2), help="Internal cabinet height")
        D_box_in = b3.number_input(f"Internal Depth D ({len_lbl})", value=round(500.0 / len_scale, 2), help="Internal cabinet depth")

        if preset == "Sealed":
            fill_pct = b4.slider("Polyfill / Stuffing (%)", 0, 100, 25, 5, help="Increases effective acoustic volume (up to ~15%) and renders stuffing zone on blueprint")
            port_style, num_ports, p_dia_in, p_w_in, p_h_in, p_len_in = "None", 0, 0.0, 0.0, 0.0, 0.0
        else:
            fill_pct = 0
            st.markdown("<h4>Port / Vent Configuration</h4>", unsafe_allow_html=True)
            p1, p2, p3, p4 = st.columns(4)
            port_style = p1.selectbox(
                "Port Type & Wall Sharing",
                [
                    "Round Port (Unflanged)",
                    "Aero-Port (Flared Both Ends)",
                    "Slot Vent (No Shared Walls)",
                    "Slot Vent (1 Shared Wall)",
                    "Slot Vent (3 Shared Walls)"
                ],
                help="Selects port geometry and boundary end-correction factor."
            )
            if "Slot" in port_style:
                num_ports = 1
                if "3 Shared" in port_style:
                    p_w_in = p2.number_input(f"Slot Width ({len_lbl})", value=round(W_in, 2), disabled=True, help="Spans full internal width W when sharing 3 walls")
                else:
                    p_w_in = p2.number_input(f"Slot Width ({len_lbl})", value=round(400.0 / len_scale, 2))
                p_h_in = p3.number_input(f"Slot Height ({len_lbl})", value=round(75.0 / len_scale, 2))
                p_dia_in = 150.0 / len_scale
            else:
                num_ports = p2.number_input("Number of Ports", min_value=1, max_value=6, value=1, step=1)
                p_dia_in = p3.number_input(f"Port Inner Dia ({len_lbl})", value=round(152.4 / len_scale, 2))
                p_w_in = 400.0 / len_scale
                p_h_in = 75.0 / len_scale
            p_len_in = p4.number_input(f"Physical Length ({len_lbl})", value=round(350.0 / len_scale, 2), help="Physical length along the port centerline")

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
        cutout_in = a3.number_input(f"Cutout Dia ({d_len_lbl}, 0=auto)", value=round(424.0 / d_len_scale, 2), help="Baffle cutout diameter (auto-estimated from Sd if 0)")
        v_cone_in = a3.number_input(f"V_cone ({d_vol_lbl}, 0=auto)", value=0.0, step=0.1, help="Cone cavity volume added to low resonator (auto-estimated from Sd if 0)")
        v_disp_in = a4.number_input(f"V_disp ({d_vol_lbl}, 0=auto)", value=0.0, step=0.1, help="Motor/basket volume subtracted from high resonator (auto-estimated from Sd if 0)")

with diag_col:
    st.markdown("<div style='margin-top: 0.45rem;'></div>", unsafe_allow_html=True)
    cutout_draw_mm = (cutout_in * d_len_scale) if cutout_in > 0 else (2.0 * np.sqrt(((Sd_in * d_area_scale) * 1e-4) / np.pi) * 1080.0)
    if is_paraflex:
        if preset == "Type O End-Firing" and pf_input_mode.startswith("Parametric"):
            st.subheader("Live Parametric Blueprint")
            pf_fig = draw_paraflex_o_end_blueprint(
                L_ext_in * len_scale, H_ext_in * len_scale, t_box_in * len_scale,
                H_low_in * len_scale, H_high_in * len_scale, drv_offset_in * len_scale,
                tap_e1_in * len_scale, cutout_draw_mm
            )
            st.pyplot(pf_fig)
        else:
            st.subheader("Topology Reference (Side View)")
            diag_file = p_data["img"]
            if diag_file and os.path.exists(diag_file):
                st.image(diag_file, use_container_width=True)
            else:
                st.info(
                    f"**{preset} Side View**\n\n"
                    f"Upload `{diag_file}` to GitHub to display the reference drawing here.\n\n"
                    "• **Low:** `H_low`, `L1`, `L2`, `L3`\n"
                    "• **High:** `H_high`, `H1`, `H2`, `H3`\n"
                    "• **Exit:** `H_exit`, `E1`"
                )
    else:
        st.subheader("Live Enclosure Blueprint")
        bp_fig = draw_box_blueprint(
            W_in * len_scale, H_box_in * len_scale, D_box_in * len_scale, t_box_in * len_scale,
            cutout_draw_mm, preset == "Bass Reflex (Ported)", port_style, num_ports,
            p_dia_in * len_scale, p_w_in * len_scale, p_h_in * len_scale, p_len_in * len_scale, fill_pct
        )
        st.pyplot(bp_fig)
# --- CONVERT INPUTS TO SI UNITS & AUTO-DERIVE MISSING SPECS ---
rho, c = 1.204, 343.0
Sd_single = (Sd_in * d_area_scale) * 1e-4
Vas_single = (Vas_in * d_vol_scale) * 1e-3
Le = Le_mh * 1e-3
Xmax_mm = Xmax_in * d_len_scale

cutout_m = ((cutout_in * d_len_scale) * 1e-3) if cutout_in > 0 else (2.0 * np.sqrt(Sd_single / np.pi) * 1.08)
v_cone_single = ((v_cone_in * d_vol_scale) * 1e-3) if v_cone_in > 0 else (0.082 * Sd_single)
v_disp_single = ((v_disp_in * d_vol_scale) * 1e-3) if v_disp_in > 0 else (0.115 * Sd_single)

Sd = Sd_single * drivers_per_cab
Vas = Vas_single * drivers_per_cab
v_cone = v_cone_single * drivers_per_cab
v_disp = v_disp_single * drivers_per_cab

W = (W_in * len_scale) * 1e-3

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

if Mms_g > 0 and Qes > 0 and Bl_in > 0:
    implied_qes = (ws * Mms_single * Re) / (Bl_single**2)
    if abs(implied_qes - Qes) / Qes > 0.05:
        st.warning(
            f"**T/S Parameter Mismatch:** Your entered **Mms ({Mms_g:.1f} g)** with Bl={Bl_single:.1f} and Re={Re:.2f} Ω "
            f"implies **Qes = {implied_qes:.3f}**, which differs from your entered **Qes = {Qes:.3f}**. "
            f"The solver is using your entered Mms ({Mms_g:.1f} g) and Bl ({Bl_single:.1f} T·m)."
        )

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
if env_mode == "Outdoor / Open Ground":
    env_mult = 1.0
    cabin_gain = False
elif env_mode == "Large Indoor / Wall-Loaded":
    env_mult = 2.0
    cabin_gain = False
elif env_mode == "Home Theater / Corner-Loaded":
    env_mult = 4.0
    cabin_gain = False
else:
    env_mult = 4.0
    cabin_gain = True

# --- PREPARE TOPOLOGY GEOMETRY ---
if is_paraflex:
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
else:
    H_box = (H_box_in * len_scale) * 1e-3
    D_box = (D_box_in * len_scale) * 1e-3
    V_gross = W * H_box * D_box
    if preset == "Bass Reflex (Ported)":
        p_len_m = (p_len_in * len_scale) * 1e-3
        if "Slot" in port_style:
            pw_m = W if "3 Shared" in port_style else (p_w_in * len_scale) * 1e-3
            ph_m = (p_h_in * len_scale) * 1e-3
            A_port_total = pw_m * ph_m
            A_port_single = A_port_total
            V_port_disp = A_port_total * p_len_m
        else:
            pd_m = (p_dia_in * len_scale) * 1e-3
            A_port_single = np.pi * (pd_m / 2.0)**2
            A_port_total = A_port_single * num_ports
            V_port_disp = A_port_total * p_len_m

        k_map = {
            "Round Port (Unflanged)": 0.732,
            "Aero-Port (Flared Both Ends)": 0.850,
            "Slot Vent (No Shared Walls)": 0.732,
            "Slot Vent (1 Shared Wall)": 0.850,
            "Slot Vent (3 Shared Walls)": 1.150
        }
        k_end = k_map.get(port_style, 0.732)
        d_eq = 2.0 * np.sqrt(A_port_single / np.pi)
        L_port_eff = p_len_m + k_end * d_eq
    else:
        A_port_total, L_port_eff, V_port_disp = 0.0, 0.0, 0.0

    V_net = max(0.002, (V_gross - v_disp - V_port_disp) * (1.0 + 0.15 * (fill_pct / 100.0)))
    Cab_box = V_net / (rho * c**2)

# --- SOLVER ---
loss = 0.008

def simulate_freq(f):
    w = 2 * np.pi * f
    Z0 = rho * c

    if is_paraflex:
        k = w / c * (1 + loss * (1 - 1j))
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
        Ze = (Re_cab + 0j) if Le_cab <= 0 else (Re_cab + Le_cab * ((2*np.pi*1000.0)**0.3) * ((1j*w)**0.7) if lossy_le_active else Re_cab + 1j*w*Le_cab)
        Zin = Ze + Bl**2 / Zm
        v = Bl * (V_CAB / Zin) / Zm
        U_rad_total = (v * Sd * p[m] / Zr_cab) * num_cabs
    else:
        Zab = 1.0 / (1j * w * Cab_box)
        if preset == "Bass Reflex (Ported)":
            Map = rho * L_port_eff / A_port_total
            Rap = (rho * w * L_port_eff / A_port_total) * 0.03
            Zap = Rap + 1j * w * Map
            Za = (Zab * Zap) / (Zab + Zap)
        else:
            Za = Zab

        Zm = Rms + 1j * w * Mms + 1.0 / (1j * w * Cms) + Sd**2 * Za
        Ze = (Re_cab + 0j) if Le_cab <= 0 else (Re_cab + Le_cab * ((2*np.pi*1000.0)**0.3) * ((1j*w)**0.7) if lossy_le_active else Re_cab + 1j*w*Le_cab)
        Zin = Ze + Bl**2 / Zm
        v = Bl * (V_CAB / Zin) / Zm
        U_d = v * Sd
        if preset == "Bass Reflex (Ported)":
            U_p = -U_d * (Zab / (Zab + Zap))
            U_rad_total = (U_d + U_p) * num_cabs
        else:
            U_rad_total = U_d * num_cabs

    spl = 20 * np.log10(max(env_mult * rho * f * abs(U_rad_total) / 20e-6, 1e-12))
    if cabin_gain and f < 55.0:
        spl += 12.0 * np.log2(55.0 / f)

    xpk = np.sqrt(2) * abs(v) / w * 1000.0
    return spl, abs(Zin) / num_cabs, np.angle(Zin, deg=True), xpk

freqs = np.arange(15.0, 200.1, 0.25)
res = np.array([simulate_freq(f) for f in freqs])
spl, z_mag, z_ph, x_pk = res[:, 0], res[:, 1], res[:, 2], res[:, 3]

# --- KEY METRICS ---
z_mins = np.where((z_mag[1:-1] < z_mag[:-2]) & (z_mag[1:-1] <= z_mag[2:]))[0] + 1
z_maxs = np.where((z_mag[1:-1] > z_mag[:-2]) & (z_mag[1:-1] >= z_mag[2:]))[0] + 1

v_limit = V_CAB * Xmax_mm / np.maximum(x_pk, 1e-6)
band_mask = (freqs >= 25) & (freqs <= 120)
min_v_lim = v_limit[band_mask].min()
min_v_freq = freqs[band_mask][v_limit[band_mask].argmin()]

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Per-Cab Drive", f"{V_CAB:.2f} Vrms")
if is_paraflex:
    m2.metric("Low Tuning (Fb1)", f"{freqs[z_mins[0]]:.1f} Hz" if len(z_mins) > 0 else "—")
    m3.metric("High Tuning (Fb2)", f"{freqs[z_mins[1]]:.1f} Hz" if len(z_mins) > 1 else "—")
elif preset == "Bass Reflex (Ported)":
    m2.metric("Box Tuning (Fb)", f"{freqs[z_mins[0]]:.1f} Hz" if len(z_mins) > 0 else "—")
    m3.metric("Net Volume", f"{(V_net * 1000.0) / vol_scale:.2f} {vol_lbl}")
else:
    m2.metric("System Fc", f"{freqs[z_maxs[0]]:.1f} Hz" if len(z_maxs) > 0 else "—")
    m3.metric("Net Volume", f"{(V_net * 1000.0) / vol_scale:.2f} {vol_lbl}")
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

#--- EXPORT CSV ---

df = pd.DataFrame({"Hz": freqs, "SPL_dB": spl, "Z_ohm": z_mag, "Z_phase_deg": z_ph, "X_mm_peak": x_pk})
st.download_button("Download Simulation CSV", df.to_csv(index=False), file_name=f"{preset.replace(' ', '_')}_sim.csv", mime="text/csv")