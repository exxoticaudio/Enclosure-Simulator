import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

def draw_box_blueprint(W_mm, H_mm, D_mm, t_mm, cutout_mm, is_ported, port_style, num_ports, p_dia_mm, p_w_mm, p_h_mm, p_len_mm, drivers_per_cab, W_disp, H_disp, D_disp, t_disp, len_lbl, fill_pct=0):
    fig_bp, (ax_f, ax_s) = plt.subplots(1, 2, figsize=(5.4, 3.3), facecolor="#0e1117")
    for ax in (ax_f, ax_s):
        ax.set_facecolor("#161b22")
        ax.set_aspect("equal")
        ax.axis("off")

    Wo, Ho, Do = W_mm + 2 * t_mm, H_mm + 2 * t_mm, D_mm + 2 * t_mm

    # --- FRONT VIEW ---
    # Solid outer baffle frame + dark interior cavity
    ax_f.add_patch(patches.Rectangle((0, 0), Wo, Ho, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=1))
    ax_f.add_patch(patches.Rectangle((t_mm, t_mm), W_mm, H_mm, lw=1.0, ec="#94a3b8", fc="#1e293b", zorder=2))

    r_drv = min(cutout_mm / 2.0, W_mm * 0.44, H_mm * 0.36)
    drv_y = t_mm + H_mm * 0.62 if is_ported else t_mm + H_mm * 0.50
    if drivers_per_cab == 1:
        ax_f.add_patch(patches.Circle((Wo / 2.0, drv_y), r_drv, lw=1.8, ec="#f97316", fc="#0f172a", zorder=4))
    else:
        xs = np.linspace(t_mm + r_drv * 1.15, Wo - t_mm - r_drv * 1.15, min(drivers_per_cab, 2))
        for cx in xs:
            ax_f.add_patch(patches.Circle((cx, drv_y), r_drv * 0.78, lw=1.6, ec="#f97316", fc="#0f172a", zorder=4))

    if is_ported:
        if "Slot" in port_style:
            pw_draw = W_mm if "3 Shared" in port_style else min(p_w_mm, W_mm)
            ph_draw = min(p_h_mm, H_mm * 0.40)
            px = t_mm + (W_mm - pw_draw) / 2.0
            py = t_mm if ("1 Shared" in port_style or "3 Shared" in port_style) else (t_mm + H_mm * 0.10)
            # Solid port wall surrounding yellow vent opening
            ax_f.add_patch(patches.Rectangle((px - t_mm, py - t_mm), pw_draw + 2 * t_mm, ph_draw + 2 * t_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=3))
            ax_f.add_patch(patches.Rectangle((px, py), pw_draw, ph_draw, lw=1.2, ec="#facc15", fc="#eab308", alpha=0.55, zorder=4))
        else:
            pr = min(p_dia_mm / 2.0, W_mm * 0.22)
            pxs = np.linspace(t_mm + pr * 1.5, Wo - t_mm - pr * 1.5, num_ports) if num_ports > 1 else [Wo / 2.0]
            for px in pxs:
                ax_f.add_patch(patches.Circle((px, t_mm + H_mm * 0.18), pr + t_mm * 0.45, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=3))
                ax_f.add_patch(patches.Circle((px, t_mm + H_mm * 0.18), pr, lw=1.2, ec="#facc15", fc="#eab308", alpha=0.55, zorder=4))
                if "Aero" in port_style:
                    ax_f.add_patch(patches.Circle((px, t_mm + H_mm * 0.18), pr * 1.25, lw=0.9, ec="#fde047", ls=":", fc="none", zorder=5))

    ax_f.set_xlim(-Wo * 0.08, Wo * 1.08)
    ax_f.set_ylim(-Ho * 0.14, Ho * 1.12)
    ax_f.set_title("Front View", color="#e6edf3", fontsize=9, pad=2)
    ax_f.text(Wo / 2.0, -Ho * 0.09, f"W: {W_disp:.1f}{len_lbl}  H: {H_disp:.1f}{len_lbl}", color="#94a3b8", fontsize=7.5, ha="center")

    # --- SIDE CUTAWAY VIEW ---
    ax_s.add_patch(patches.Rectangle((t_mm, t_mm), D_mm, H_mm, lw=0, fc="#1e293b", zorder=1))

    # Solid top, bottom, and rear walls
    ax_s.add_patch(patches.Rectangle((0, 0), Do, t_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
    ax_s.add_patch(patches.Rectangle((0, Ho - t_mm), Do, t_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
    ax_s.add_patch(patches.Rectangle((Do - t_mm, 0), t_mm, Ho, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

    # Front baffle wall (split around port exit when ported)
    if is_ported:
        ph_draw = min(p_h_mm if "Slot" in port_style else p_dia_mm, H_mm * 0.40)
        py_s = t_mm if ("Slot" in port_style and ("1 Shared" in port_style or "3 Shared" in port_style)) else (t_mm + H_mm * 0.12)
        if py_s > t_mm:
            ax_s.add_patch(patches.Rectangle((0, t_mm), t_mm, py_s - t_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        if py_s + ph_draw < Ho - t_mm:
            ax_s.add_patch(patches.Rectangle((0, py_s + ph_draw), t_mm, (Ho - t_mm) - (py_s + ph_draw), lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

        # Yellow port air path + solid gray port walls
        straight_len = min(p_len_mm, D_mm * 0.85)
        ax_s.add_patch(patches.Rectangle((0, py_s), straight_len, ph_draw, lw=0, fc="#eab308", alpha=0.45, zorder=2))
        ax_s.plot([t_mm / 2.0, t_mm / 2.0], [py_s, py_s + ph_draw], color="#facc15", ls="--", lw=1.4, zorder=5)

        if p_len_mm <= D_mm * 0.85:
            # Straight port walls
            if py_s > t_mm:
                ax_s.add_patch(patches.Rectangle((t_mm, py_s - t_mm), straight_len - t_mm, t_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
            ax_s.add_patch(patches.Rectangle((t_mm, py_s + ph_draw), straight_len - t_mm, t_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        else:
            # L-bend port with solid outer and inner port walls
            rem_len = min(p_len_mm - straight_len, H_mm * 0.55)
            ax_s.add_patch(patches.Rectangle((straight_len - ph_draw, py_s + ph_draw), ph_draw, rem_len, lw=0, fc="#eab308", alpha=0.45, zorder=2))
            if py_s > t_mm:
                ax_s.add_patch(patches.Rectangle((t_mm, py_s - t_mm), straight_len, t_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
            ax_s.add_patch(patches.Rectangle((t_mm, py_s + ph_draw), max(0.0, (straight_len - ph_draw - t_mm) - t_mm), t_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
            ax_s.add_patch(patches.Rectangle((straight_len, py_s), t_mm, ph_draw + rem_len, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
            ax_s.add_patch(patches.Rectangle((straight_len - ph_draw - t_mm, py_s + ph_draw), t_mm, rem_len, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
    else:
        ax_s.add_patch(patches.Rectangle((0, t_mm), t_mm, H_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        if fill_pct > 0:
            stuff_depth = D_mm * (0.25 + 0.55 * (fill_pct / 100.0))
            stuff_x = t_mm + D_mm - stuff_depth
            ax_s.add_patch(
                patches.Rectangle((stuff_x, t_mm + 4), stuff_depth - 4, H_mm - 8, lw=1.0, ec="#a78bfa", fc="#4c1d95", alpha=0.35, hatch="...", zorder=2)
            )
            ax_s.text(stuff_x + stuff_depth / 2.0, t_mm + H_mm * 0.5, f"Polyfill\n({fill_pct}%)", color="#ddd6fe", fontsize=7.5, ha="center", va="center", zorder=3)

    # Driver cutout frame on front baffle in Side Cutaway
    drv_s_y = t_mm + H_mm * 0.62 if is_ported else t_mm + H_mm * 0.50
    drv_h_draw = min(cutout_mm, H_mm * (0.45 if is_ported else 0.72))
    ax_s.add_patch(patches.Rectangle((-3, drv_s_y - drv_h_draw / 2.0), t_mm + 6, drv_h_draw, lw=1.6, ec="#f97316", fc="#0f172a", zorder=6))

    ax_s.set_xlim(-Do * 0.08, Do * 1.08)
    ax_s.set_ylim(-Ho * 0.14, Ho * 1.12)
    ax_s.set_title("Side Cutaway", color="#e6edf3", fontsize=9, pad=2)
    ax_s.text(Do / 2.0, -Ho * 0.09, f"D: {D_disp:.1f}{len_lbl} (t={t_disp:.2f}{len_lbl})", color="#94a3b8", fontsize=7.5, ha="center")

    plt.tight_layout(pad=0.3)
    return fig_bp


def _draw_nodes(ax, pts):
    for lbl, (x, y) in pts.items():
        ax.plot(x, y, "o", color="#facc15", markersize=3.5, zorder=6)
        ax.text(x, y + 10, lbl, color="#fef08a", fontsize=6.8, fontweight="bold", ha="center", va="bottom", zorder=7)
def draw_paraflex_blueprint(preset, L_ext, H_ext, t, H_low, H_high, drv_x, tap_off, exit_sz, cutout_mm, len_scale, len_lbl, show_nodes=False):
    fig_pf, ax = plt.subplots(figsize=(5.4, 3.3), facecolor="#0e1117")
    ax.set_facecolor("#161b22")
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(patches.Rectangle((0, 0), L_ext, H_ext, lw=1.6, ec="#94a3b8", fc="#1e293b"))

    if preset == "Type O End-Firing":
        # Exit S5 is on the LEFT (x=0); Rear Wall S6 & Driver are on the RIGHT (x=L_ext)
        baffle_y = t + H_high
        y_low1 = baffle_y + t
        mid_y = y_low1 + H_low
        y_low2 = mid_y + t

        # Throat S3/L3 is centered at tap_off from the LEFT exit mouth (x=0)
        tap_cx = np.clip(tap_off, t + H_low * 0.6, L_ext - t - cutout_mm - H_low * 0.8)
        open_l = tap_cx - H_low / 2.0
        open_r = tap_cx + H_low / 2.0

        # Color zones: Yellow Shared Exit (left), Orange High Chamber (right), Blue Low Resonator (top)
        ax.add_patch(patches.Rectangle((0, t), open_l, H_high, lw=0, fc="#eab308", alpha=0.45))
        ax.add_patch(patches.Rectangle((open_l, t), (L_ext - t) - open_l, H_high, lw=0, fc="#ea580c", alpha=0.45))
        ax.add_patch(patches.Rectangle((t, y_low1), L_ext - 2 * t, (H_ext - t) - y_low1, lw=0, fc="#0284c7", alpha=0.35))

        # Solid Outer Perimeter Walls (Left wall only above H_high so S5 exit is open on left)
        ax.add_patch(patches.Rectangle((0, 0), L_ext, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Bottom
        ax.add_patch(patches.Rectangle((0, H_ext - t), L_ext, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Top
        ax.add_patch(patches.Rectangle((L_ext - t, 0), t, H_ext, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Right rear wall
        ax.add_patch(patches.Rectangle((0, baffle_y), t, H_ext - baffle_y, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Upper-left wall

        # Solid Horizontal Baffle (left lip from x=0 to open_l, and right deck from open_r to right wall)
        if open_l > 0:
            ax.add_patch(patches.Rectangle((0, baffle_y), open_l, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((open_r, baffle_y), (L_ext - t) - open_r, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

        # Solid Vertical Wall at open_r (S1 starts on its right face; S3 drops down its left face)
        ax.add_patch(patches.Rectangle((open_r, baffle_y), t, mid_y - baffle_y + t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

        # Solid Floating Middle Horizontal Divider (gaps of H_low on BOTH left and right ends)
        div_l = t + H_low
        div_r = L_ext - t - H_low
        if div_r > div_l + 20:
            ax.add_patch(patches.Rectangle((div_l, mid_y), div_r - div_l, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

        # Dashed Throat Opening & Driver on Right Side of Baffle
        ax.plot([open_l, open_r], [baffle_y + t / 2.0, baffle_y + t / 2.0], color="#38bdf8", ls="--", lw=1.5, zorder=5)
        drv_cx = np.clip((L_ext - t) - drv_x, open_r + t + cutout_mm * 0.52, (L_ext - t) - cutout_mm * 0.48)
        ax.add_patch(patches.Rectangle((drv_cx - cutout_mm / 2.0, baffle_y - 4), cutout_mm, t + 8, lw=1.6, ec="#f97316", fc="#0f172a", zorder=6))
        ax.text(drv_cx, baffle_y + t / 2.0, "Driver", color="#ffedd5", fontsize=7.2, ha="center", va="center", fontweight="bold", zorder=7)
        ax.text(open_l / 2.0, t + H_high * 0.25, f"Exit S5\n(E1={tap_off/len_scale:.0f}{len_lbl})", color="#fef08a", fontsize=7.0, ha="center", zorder=6)

        if show_nodes:
            _draw_nodes(ax, {
                "S1": (open_r + t + 14, y_low1 + H_low * 0.5), "S2": (drv_cx, y_low1 + H_low * 0.45),
                "S3": (tap_cx, y_low1 + H_low * 0.5), "J": (open_l * 0.65, t + H_high * 0.5),
                "S5": (14, t + H_high * 0.5), "S6": (L_ext - t - 16, t + H_high * 0.5),
                "S7": (drv_cx, t + H_high * 0.5), "S8": (open_r + 18, t + H_high * 0.5)
            })

    elif preset == "Type O (Standard)":
        # Exit S5 & H_low drop chute are on the LEFT; Driver & Rear Wall S6 are on the RIGHT
        baffle_y = t + H_high
        y_low1 = baffle_y + t
        mid_y = y_low1 + H_low
        y_low2 = mid_y + t

        open_l = t
        open_r = t + H_low

        # Downward exit mouth S5 of width exit_sz centered at tap_off from left inner wall (t)
        exit_w = np.clip(exit_sz, 50.0, L_ext * 0.55)
        exit_cx = np.clip(t + tap_off, t + exit_w / 2.0, L_ext - t - exit_w / 2.0)
        ex_l = exit_cx - exit_w / 2.0
        ex_r = exit_cx + exit_w / 2.0

        # Color zones: Yellow Exit Zone (left bottom), Orange High Chamber (right bottom), Blue Low Resonator (top)
        ax.add_patch(patches.Rectangle((t, t), max(exit_w, ex_r - t), H_high, lw=0, fc="#eab308", alpha=0.45))
        ax.add_patch(patches.Rectangle((max(t + exit_w, ex_r), t), (L_ext - t) - max(t + exit_w, ex_r), H_high, lw=0, fc="#ea580c", alpha=0.45))
        ax.add_patch(patches.Rectangle((t, y_low1), L_ext - 2 * t, (H_ext - t) - y_low1, lw=0, fc="#0284c7", alpha=0.35))

        # Solid Outer Perimeter Walls (Bottom wall open across downward exit mouth ex_l..ex_r)
        ax.add_patch(patches.Rectangle((0, H_ext - t), L_ext, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Top
        ax.add_patch(patches.Rectangle((0, 0), t, H_ext, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Left wall
        ax.add_patch(patches.Rectangle((L_ext - t, 0), t, H_ext, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Right rear wall
        if ex_l > 0:
            ax.add_patch(patches.Rectangle((0, 0), ex_l, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Bottom-left floor
        if ex_r < L_ext:
            ax.add_patch(patches.Rectangle((ex_r, 0), L_ext - ex_r, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Bottom-right floor

        # Solid Internal Walls (Horizontal baffle from open_r to right wall + vertical chute wall at open_r + middle divider)
        ax.add_patch(patches.Rectangle((open_r, baffle_y), (L_ext - t) - open_r, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((open_r, baffle_y), t, mid_y - baffle_y + t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        div_r = L_ext - t - H_low
        if div_r > open_r + t + 20:
            ax.add_patch(patches.Rectangle((open_r, mid_y), div_r - open_r, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

        # Dashed Throat Opening, Downward Exit Mouth & Driver on Right Baffle
        ax.plot([open_l, open_r], [baffle_y + t / 2.0, baffle_y + t / 2.0], color="#38bdf8", ls="--", lw=1.5, zorder=5)
        ax.plot([ex_l, ex_r], [t / 2.0, t / 2.0], color="#facc15", ls="--", lw=1.5, zorder=5)

        drv_cx = np.clip((L_ext - t) - drv_x, open_r + t + cutout_mm * 0.52, (L_ext - t) - cutout_mm * 0.48)
        ax.add_patch(patches.Rectangle((drv_cx - cutout_mm / 2.0, baffle_y - 4), cutout_mm, t + 8, lw=1.6, ec="#f97316", fc="#0f172a", zorder=6))
        ax.text(drv_cx, baffle_y + t / 2.0, "Driver", color="#ffedd5", fontsize=7.2, ha="center", va="center", fontweight="bold", zorder=7)
        ax.text(exit_cx, t + H_high * 0.22, f"Down Exit S5\n(W={exit_w/len_scale:.0f}{len_lbl})", color="#fef08a", fontsize=7.0, ha="center", zorder=6)

        if show_nodes:
            _draw_nodes(ax, {
                "S1": (open_r + t + 14, y_low1 + H_low * 0.5), "S2": (drv_cx, y_low1 + H_low * 0.45),
                "S3": ((open_l + open_r) * 0.5, y_low1 + H_low * 0.5), "J": (exit_cx, t + H_high * 0.5),
                "S5": (exit_cx, 12), "S6": (L_ext - t - 16, t + H_high * 0.5),
                "S7": (drv_cx, t + H_high * 0.5), "S8": (ex_r + 25, t + H_high * 0.5)
            })

    elif preset == "Type C":
        y_bot_blue = t
        y_div1 = y_bot_blue + H_low
        y_orange = y_div1 + t
        y_top_baffle = y_orange + H_high
        y_top_blue = y_top_baffle + t

        tap_cx = np.clip(L_ext - tap_off, t + H_low + t + H_low * 0.6, L_ext - H_low * 0.5)
        open_l = tap_cx - H_low / 2.0
        open_r = tap_cx + H_low / 2.0

        # Color zones: Blue Low Resonator, Orange High Chamber, Yellow Shared Exit
        ax.add_patch(patches.Rectangle((t, y_bot_blue), L_ext - 2 * t, H_low, lw=0, fc="#0284c7", alpha=0.35))
        ax.add_patch(patches.Rectangle((t, y_div1), H_low, y_top_blue - y_div1, lw=0, fc="#0284c7", alpha=0.35))
        ax.add_patch(patches.Rectangle((t, y_top_blue), L_ext - 2 * t, max(10.0, (H_ext - t) - y_top_blue), lw=0, fc="#0284c7", alpha=0.35))

        ax.add_patch(patches.Rectangle((t + H_low + t, y_orange), open_r - (t + H_low + t), H_high, lw=0, fc="#ea580c", alpha=0.45))
        if open_r < L_ext:
            ax.add_patch(patches.Rectangle((open_r, y_orange), L_ext - open_r, H_high, lw=0, fc="#eab308", alpha=0.45))

        # Solid Outer Perimeter Walls (Right wall open across H_high exit mouth)
        ax.add_patch(patches.Rectangle((0, 0), L_ext, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Bottom
        ax.add_patch(patches.Rectangle((0, H_ext - t), L_ext, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Top
        ax.add_patch(patches.Rectangle((0, 0), t, H_ext, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Left wall
        ax.add_patch(patches.Rectangle((L_ext - t, y_top_baffle), t, H_ext - y_top_baffle, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Top-right S1 cap
        ax.add_patch(patches.Rectangle((L_ext - t, 0), t, y_orange, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Bottom-right cap

        # Solid Inner Walls framing the nested Orange Chamber
        ax.add_patch(patches.Rectangle((t + H_low, y_div1), t, H_high + 2 * t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Inner left S6 wall
        ax.add_patch(patches.Rectangle((t + H_low + t, y_top_baffle), L_ext - (t + H_low + t), t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Top baffle
        ax.add_patch(patches.Rectangle((t + H_low + t, y_div1), max(0.0, open_l - (t + H_low + t)), t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Bottom floor left of tap
        if open_r < L_ext:
            ax.add_patch(patches.Rectangle((open_r, y_div1), L_ext - open_r, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Bottom lip right of tap

        # Dashed Throat Opening & Driver on Top Baffle
        ax.plot([open_l, open_r], [y_div1 + t / 2.0, y_div1 + t / 2.0], color="#38bdf8", ls="--", lw=1.5, zorder=5)
        drv_cx = np.clip(t + H_low + t + drv_x, t + H_low + t + cutout_mm * 0.48, L_ext - t - cutout_mm * 0.48)
        ax.add_patch(patches.Rectangle((drv_cx - cutout_mm / 2.0, y_top_baffle - 4), cutout_mm, t + 8, lw=1.6, ec="#f97316", fc="#0f172a", zorder=6))
        ax.text(drv_cx, y_top_baffle + t / 2.0, "Driver", color="#ffedd5", fontsize=7.2, ha="center", va="center", fontweight="bold", zorder=7)
        if open_r < L_ext:
            ax.text((open_r + L_ext) / 2.0, y_orange + H_high * 0.25, f"Exit S5\n(E1={tap_off/len_scale:.0f}{len_lbl})", color="#fef08a", fontsize=7.0, ha="center", zorder=6)

        if show_nodes:
            _draw_nodes(ax, {
                "S1": (L_ext - t - 16, y_top_blue + H_low * 0.5), "S2": (drv_cx, y_top_blue + H_low * 0.4),
                "S3": (tap_cx, y_bot_blue + H_low * 0.5), "J": ((open_r + L_ext) * 0.5, y_orange + H_high * 0.5),
                "S5": (L_ext - 12, y_orange + H_high * 0.5), "S6": (t + H_low + t + 16, y_orange + H_high * 0.5),
                "S7": (drv_cx, y_orange + H_high * 0.5), "S8": (open_l - 25, y_orange + H_high * 0.5)
            })


    else:  # Type A (Downward Exit S5 + Right H_low Drop Chute + 3-Pass Upper Fold)
        baffle_y = t + H_high
        open_r = L_ext - t
        open_l = open_r - H_low

        # Downward exit mouth S5 of width exit_sz centered at tap_off from left inner wall (t)
        exit_w = np.clip(exit_sz, 50.0, L_ext * 0.55)
        exit_cx = np.clip(t + tap_off, t + exit_w / 2.0, L_ext - t - exit_w / 2.0)
        ex_l = exit_cx - exit_w / 2.0
        ex_r = exit_cx + exit_w / 2.0

        # Color zones: Orange High Chamber (left bottom), Yellow Shared Exit (right/exit bottom), Blue Low Resonator (top)
        ax.add_patch(patches.Rectangle((t, t), max(0.0, ex_l - t), H_high, lw=0, fc="#ea580c", alpha=0.45))
        ax.add_patch(patches.Rectangle((ex_l, t), (L_ext - t) - ex_l, H_high, lw=0, fc="#eab308", alpha=0.45))
        ax.add_patch(patches.Rectangle((t, baffle_y + t), L_ext - 2 * t, max(20.0, (H_ext - t) - (baffle_y + t)), lw=0, fc="#0284c7", alpha=0.35))

        # Solid Outer Perimeter Walls (Bottom wall open across downward exit mouth ex_l..ex_r)
        ax.add_patch(patches.Rectangle((0, H_ext - t), L_ext, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Top
        ax.add_patch(patches.Rectangle((0, 0), t, H_ext, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Left wall
        ax.add_patch(patches.Rectangle((L_ext - t, 0), t, H_ext, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Right rear wall
        if ex_l > 0:
            ax.add_patch(patches.Rectangle((0, 0), ex_l, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Bottom-left floor
        if ex_r < L_ext:
            ax.add_patch(patches.Rectangle((ex_r, 0), L_ext - ex_r, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))  # Bottom-right floor

        # Solid Horizontal Baffle (runs from left wall t to open_l, leaving H_low drop chute at far right)
        ax.add_patch(patches.Rectangle((t, baffle_y), max(40.0, open_l - t), t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

        # Vertical wall on left side of right-hand drop chute (from baffle_y up through 2nd pass)
        rem_h = max(60.0, (H_ext - t) - (baffle_y + t) - 2 * t)
        pass_h = rem_h / 3.0
        y_div1 = baffle_y + t + pass_h
        y_div2 = y_div1 + t + pass_h

        ax.add_patch(patches.Rectangle((open_l - t, baffle_y), t, (y_div2 + t) - baffle_y, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        # Lower horizontal divider: anchored to LEFT outer wall (t), leaves H_low gap on RIGHT before vertical wall
        ax.add_patch(patches.Rectangle((t, y_div1), max(30.0, (open_l - t - H_low) - t), t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        # Upper horizontal divider: leaves H_low gap on LEFT, anchored into vertical drop wall at open_l - t
        ax.add_patch(patches.Rectangle((t + H_low, y_div2), max(30.0, (open_l - t) - (t + H_low)), t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

        # Dashed Throat Opening, Downward Exit Mouth & Driver on Left-Center Baffle
        ax.plot([open_l, open_r], [baffle_y + t / 2.0, baffle_y + t / 2.0], color="#38bdf8", ls="--", lw=1.5, zorder=5)
        ax.plot([ex_l, ex_r], [t / 2.0, t / 2.0], color="#facc15", ls="--", lw=1.5, zorder=5)

        drv_cx = np.clip(t + drv_x, t + cutout_mm * 0.48, open_l - t - cutout_mm * 0.48)
        ax.add_patch(patches.Rectangle((drv_cx - cutout_mm / 2.0, baffle_y - 4), cutout_mm, t + 8, lw=1.6, ec="#f97316", fc="#0f172a", zorder=6))
        ax.text(drv_cx, baffle_y + t / 2.0, "Driver", color="#ffedd5", fontsize=7.2, ha="center", va="center", fontweight="bold", zorder=7)
        ax.text(exit_cx, t + H_high * 0.22, f"Down Exit S5\n(W={exit_w/len_scale:.0f}{len_lbl})", color="#fef08a", fontsize=7.0, ha="center", zorder=6)

        if show_nodes:
            _draw_nodes(ax, {
                "S1": (t + 16, baffle_y + t + pass_h * 0.5), "S2": (drv_cx, baffle_y + t + pass_h * 0.45),
                "S3": ((open_l + open_r) * 0.5, baffle_y + t + pass_h * 0.5), "J": (exit_cx, t + H_high * 0.5),
                "S5": (exit_cx, 12), "S6": (t + 16, t + H_high * 0.5),
                "S7": (drv_cx, t + H_high * 0.5), "S8": (ex_l - 25, t + H_high * 0.5)
            })


    ax.set_xlim(-L_ext * 0.05, L_ext * 1.05)
    ax.set_ylim(-H_ext * 0.12, H_ext * 1.08)
    ax.set_title(f"Live {preset} Cutaway", color="#e6edf3", fontsize=9, pad=2)
    ax.text(L_ext / 2.0, -H_ext * 0.08, f"Ext: {L_ext/len_scale:.1f} × {H_ext/len_scale:.1f} {len_lbl}  (t={t/len_scale:.2f}{len_lbl})", color="#94a3b8", fontsize=7.5, ha="center")
    plt.tight_layout(pad=0.3)
    return fig_pf
