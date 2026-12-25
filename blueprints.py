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
    ax_f.text(Wo / 2.0, -Ho * 0.09, f"W: {W_disp:.1f}{len_lbl}  H: {H_disp:.1f}{len_lbl}", color="#94a3b8", fontsize=7.5, ha="center")

    ax_s.add_patch(patches.Rectangle((0, 0), Do, Ho, lw=1.5, ec="#94a3b8", fc="#1e293b"))
    ax_s.add_patch(patches.Rectangle((t_mm, t_mm), D_mm, H_mm, lw=1.0, ec="#475569", fc="#0f172a"))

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
        ax.add_patch(patches.Rectangle((t, t), L_ext - t, H_high, lw=1.0, ec="#fb923c", fc="#431407", alpha=0.55))
        baffle_y = t + H_high

        # Moveable full-height vertical wall + H_low opening centered at tap_off from front mouth
        tap_cx = np.clip(L_ext - tap_off, t + cutout_mm + H_low * 0.8, L_ext - t - H_low * 0.5)
        open_l = tap_cx - H_low / 2.0
        open_r = tap_cx + H_low / 2.0

        # Horizontal baffle (left of throat + right lip to mouth)
        ax.add_patch(patches.Rectangle((t, baffle_y), open_l - t, t, lw=1.0, ec="#94a3b8", fc="#334155"))
        if open_r < L_ext - t:
            ax.add_patch(patches.Rectangle((open_r, baffle_y), (L_ext - t) - open_r, t, lw=1.0, ec="#94a3b8", fc="#334155"))

        y_low1 = baffle_y + t
        mid_y = y_low1 + H_low
        y_low2 = mid_y + t

        # Lower & upper blue resonator passes bounded on the right by the full-height vertical wall
        ax.add_patch(patches.Rectangle((t, y_low1), open_r - t, H_low, lw=0.8, ec="#38bdf8", fc="#0c4a6e", alpha=0.50))
        ax.add_patch(patches.Rectangle((t, y_low2), open_r - t, H_low, lw=0.8, ec="#38bdf8", fc="#0c4a6e", alpha=0.50))

        # Middle horizontal divider from left turnaround (t + H_low) into the vertical right wall (open_r)
        ax.add_patch(patches.Rectangle((t + H_low, mid_y), max(40.0, open_r - (t + H_low)), t, lw=1.0, ec="#94a3b8", fc="#334155"))
        # Full-height vertical wall from baffle_y to top inner ceiling (H_ext - t)
        ax.add_patch(patches.Rectangle((open_r, baffle_y), t, (H_ext - t) - baffle_y, lw=1.0, ec="#94a3b8", fc="#334155"))

        ax.plot([open_l, open_r], [baffle_y + t / 2.0, baffle_y + t / 2.0], color="#38bdf8", ls="--", lw=1.4)
        drv_cx = np.clip(t + drv_x, t + cutout_mm * 0.48, open_l - cutout_mm * 0.48)
        ax.add_patch(patches.Rectangle((drv_cx - cutout_mm / 2.0, baffle_y - 3), cutout_mm, t + 6, lw=1.5, ec="#38bdf8", fc="#0f172a"))
        ax.text(drv_cx, baffle_y + t / 2.0, "Driver", color="#e0f2fe", fontsize=7.2, ha="center", va="center", fontweight="bold")
        ax.text(L_ext - tap_off / 2.0, t + H_high * 0.22, f"Exit ({H_high/len_scale:.1f}{len_lbl})", color="#fdba74", fontsize=7.2, ha="center")

        if show_nodes:
            _draw_nodes(ax, {
                "S1": (open_r - 14, y_low2 + H_low * 0.5), "S2": (drv_cx, y_low1 + H_low * 0.4),
                "S3": (tap_cx, y_low1 + H_low * 0.5), "J": (tap_cx, t + H_high * 0.65),
                "S5": (L_ext - 12, t + H_high * 0.5), "S6": (t + 16, t + H_high * 0.5),
                "S7": (drv_cx, t + H_high * 0.5), "S8": (open_l - 25, t + H_high * 0.5)
            })


    elif preset == "Type O (Standard)":
        # Fixed geometry: continuous baffle to far-right H_low drop + bottom-right down exit
        ax.add_patch(patches.Rectangle((t, t), L_ext - 2 * t, H_high, lw=1.0, ec="#fb923c", fc="#431407", alpha=0.55))
        baffle_y = t + H_high
        open_r = L_ext - t
        open_l = open_r - H_low

        ax.add_patch(patches.Rectangle((t, baffle_y), open_l - t, t, lw=1.0, ec="#94a3b8", fc="#334155"))
        y_low1 = baffle_y + t
        ax.add_patch(patches.Rectangle((t, y_low1), L_ext - 2 * t, H_low, lw=0.8, ec="#38bdf8", fc="#0c4a6e", alpha=0.50))
        mid_y = y_low1 + H_low
        # Middle divider runs from left turn (t + H_low) to right drop (open_l)
        ax.add_patch(patches.Rectangle((t + H_low, mid_y), max(40.0, open_l - (t + H_low)), t, lw=1.0, ec="#94a3b8", fc="#334155"))
        y_low2 = mid_y + t
        ax.add_patch(patches.Rectangle((t, y_low2), L_ext - 2 * t, H_low, lw=0.8, ec="#38bdf8", fc="#0c4a6e", alpha=0.50))

        # Downward exit mouth at bottom right
        exit_w = np.clip(exit_sz, 50.0, L_ext * 0.45)
        ax.add_patch(patches.Rectangle((L_ext - t - exit_w, 0), exit_w, t, lw=1.2, ec="#fb923c", fc="#161b22"))
        ax.text(L_ext - t - exit_w / 2.0, t + 14, f"Down Exit ({exit_sz/len_scale:.0f})", color="#fdba74", fontsize=7.0, ha="center")

        drv_cx = np.clip(t + drv_x, t + cutout_mm * 0.48, open_l - cutout_mm * 0.48)
        ax.add_patch(patches.Rectangle((drv_cx - cutout_mm / 2.0, baffle_y - 3), cutout_mm, t + 6, lw=1.5, ec="#38bdf8", fc="#0f172a"))
        ax.text(drv_cx, baffle_y + t / 2.0, "Driver", color="#e0f2fe", fontsize=7.2, ha="center", va="center", fontweight="bold")
        ax.plot([open_l, open_r], [baffle_y + t / 2.0, baffle_y + t / 2.0], color="#38bdf8", ls="--", lw=1.4)

        if show_nodes:
            _draw_nodes(ax, {
                "S1": (open_r - 16, y_low2 + H_low * 0.5), "S2": (drv_cx, y_low1 + H_low * 0.4),
                "S3": ((open_l + open_r) / 2.0, y_low1 + H_low * 0.5), "J": (L_ext - t - exit_w * 0.5, t + H_high * 0.45),
                "S5": (L_ext - t - exit_w * 0.5, 10), "S6": (t + 16, t + H_high * 0.5),
                "S7": (drv_cx, t + H_high * 0.5), "S8": (open_l - 35, t + H_high * 0.5)
            })
    elif preset == "Type C":
        y_bot_blue = t
        ax.add_patch(patches.Rectangle((t, y_bot_blue), L_ext - 2 * t, H_low, lw=0.8, ec="#38bdf8", fc="#0c4a6e", alpha=0.50))
        y_div1 = y_bot_blue + H_low
        tap_cx = np.clip(L_ext - tap_off, t + H_low * 1.5, L_ext - t - H_low * 0.5)
        open_l = tap_cx - H_low / 2.0
        open_r = tap_cx + H_low / 2.0

        ax.add_patch(patches.Rectangle((t, y_div1), open_l - t, t, lw=1.0, ec="#94a3b8", fc="#334155"))
        if open_r < L_ext - t:
            ax.add_patch(patches.Rectangle((open_r, y_div1), (L_ext - t) - open_r, t, lw=1.0, ec="#94a3b8", fc="#334155"))

        y_orange = y_div1 + t
        ax.add_patch(patches.Rectangle((t + H_low + t, y_orange), L_ext - (2 * t + H_low), H_high, lw=1.0, ec="#fb923c", fc="#431407", alpha=0.55))
        ax.add_patch(patches.Rectangle((t, y_orange), H_low, H_ext - y_orange - t, lw=0.8, ec="#38bdf8", fc="#0c4a6e", alpha=0.50))
        ax.add_patch(patches.Rectangle((t + H_low, y_orange), t, H_high + t, lw=1.0, ec="#94a3b8", fc="#334155"))
        y_top_blue = y_orange + H_high + t
        ax.add_patch(patches.Rectangle((t + H_low, y_top_blue), L_ext - 2 * t - H_low, H_low, lw=0.8, ec="#38bdf8", fc="#0c4a6e", alpha=0.50))

        drv_cx = np.clip(t + H_low + t + drv_x, t + H_low + t + cutout_mm * 0.48, L_ext - t - cutout_mm * 0.48)
        ax.add_patch(patches.Rectangle((drv_cx - cutout_mm / 2.0, y_orange + H_high - 3), cutout_mm, t + 6, lw=1.5, ec="#38bdf8", fc="#0f172a"))
        ax.text(drv_cx, y_orange + H_high + t / 2.0, "Driver", color="#e0f2fe", fontsize=7.2, ha="center", va="center", fontweight="bold")
        ax.plot([open_l, open_r], [y_div1 + t / 2.0, y_div1 + t / 2.0], color="#38bdf8", ls="--", lw=1.4)
        ax.text(L_ext - exit_sz / 2.0, y_orange + H_high * 0.25, f"Exit E1 ({exit_sz/len_scale:.0f})", color="#fdba74", fontsize=7.2, ha="center")

        if show_nodes:
            _draw_nodes(ax, {
                "S1": (L_ext - t - 16, y_top_blue + H_low * 0.5), "S2": (drv_cx, y_top_blue + H_low * 0.4),
                "S3": (tap_cx, y_bot_blue + H_low * 0.5), "J": (tap_cx, y_orange + H_high * 0.35),
                "S5": (L_ext - 12, y_orange + H_high * 0.5), "S6": (t + H_low + t + 16, y_orange + H_high * 0.5),
                "S7": (drv_cx, y_orange + H_high * 0.5), "S8": (open_l - 25, y_orange + H_high * 0.5)
            })

    else:  # Type A
        ax.add_patch(patches.Rectangle((t, t), L_ext - t, H_high, lw=1.0, ec="#fb923c", fc="#431407", alpha=0.55))
        baffle_y = t + H_high
        tap_cx = np.clip(L_ext - tap_off, t + cutout_mm + H_low * 0.8, L_ext - t - H_low * 0.5)
        open_l = tap_cx - H_low / 2.0
        open_r = tap_cx + H_low / 2.0

        ax.add_patch(patches.Rectangle((t, baffle_y), open_l - t, t, lw=1.0, ec="#94a3b8", fc="#334155"))
        if open_r < L_ext - t:
            ax.add_patch(patches.Rectangle((open_r, baffle_y), (L_ext - t) - open_r, t, lw=1.0, ec="#94a3b8", fc="#334155"))

        rem_h = max(60.0, H_ext - baffle_y - 4 * t)
        pass_h = rem_h / 3.0
        for idx in range(3):
            py = baffle_y + t + idx * (pass_h + t)
            ax.add_patch(patches.Rectangle((t, py), L_ext - 2 * t, pass_h, lw=0.7, ec="#38bdf8", fc="#0c4a6e", alpha=0.50))
            if idx < 2:
                div_x = (t + H_low) if idx == 0 else t
                ax.add_patch(patches.Rectangle((div_x, py + pass_h), L_ext - 2 * t - H_low, t, lw=0.9, ec="#94a3b8", fc="#334155"))

        drv_cx = np.clip(t + drv_x, t + cutout_mm * 0.48, open_l - cutout_mm * 0.48)
        ax.add_patch(patches.Rectangle((drv_cx - cutout_mm / 2.0, baffle_y - 3), cutout_mm, t + 6, lw=1.5, ec="#38bdf8", fc="#0f172a"))
        ax.text(drv_cx, baffle_y + t / 2.0, "Driver", color="#e0f2fe", fontsize=7.2, ha="center", va="center", fontweight="bold")
        ax.plot([open_l, open_r], [baffle_y + t / 2.0, baffle_y + t / 2.0], color="#38bdf8", ls="--", lw=1.4)
        ax.text(L_ext - exit_sz / 2.0, t + H_high * 0.22, f"Exit E1 ({exit_sz/len_scale:.0f})", color="#fdba74", fontsize=7.2, ha="center")

        if show_nodes:
            _draw_nodes(ax, {
                "S1": (L_ext - t - 16, baffle_y + t + 2.5 * (pass_h + t)), "S2": (drv_cx, baffle_y + t + pass_h * 0.4),
                "S3": (tap_cx, baffle_y + t + pass_h * 0.5), "J": (tap_cx, t + H_high * 0.65),
                "S5": (L_ext - 12, t + H_high * 0.5), "S6": (t + 16, t + H_high * 0.5),
                "S7": (drv_cx, t + H_high * 0.5), "S8": (open_l - 25, t + H_high * 0.5)
            })

    ax.set_xlim(-L_ext * 0.05, L_ext * 1.05)
    ax.set_ylim(-H_ext * 0.12, H_ext * 1.08)
    ax.set_title(f"Live {preset} Cutaway", color="#e6edf3", fontsize=9, pad=2)
    ax.text(L_ext / 2.0, -H_ext * 0.08, f"Ext: {L_ext/len_scale:.1f} × {H_ext/len_scale:.1f} {len_lbl}  (t={t/len_scale:.2f}{len_lbl})", color="#94a3b8", fontsize=7.5, ha="center")
    plt.tight_layout(pad=0.3)
    return fig_pf
