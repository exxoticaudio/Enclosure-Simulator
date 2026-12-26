import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

def _paraflex_side_positions(drv_cx, n_drv, W_mm, od_mm, cutout_mm, min_x, max_x):
    if n_drv <= 1:
        xs = [np.clip(drv_cx, min_x + cutout_mm * 0.48, max_x - cutout_mm * 0.48)]
        return xs, cutout_mm
    cols_wide = max(1, int((W_mm + 10.0) // (od_mm + 10.0)))
    n_along = max(1, int(np.ceil(n_drv / cols_wide)))
    if n_along == 1:
        xs = [np.clip(drv_cx, min_x + cutout_mm * 0.48, max_x - cutout_mm * 0.48)]
        return xs, cutout_mm
    pitch = od_mm + 10.0
    avail = max(40.0, max_x - min_x)
    if (n_along - 1) * pitch + cutout_mm > avail:
        pitch = max(12.0, (avail - cutout_mm) / max(1, n_along - 1))
    draw_w = min(cutout_mm, pitch * 0.86)
    span = (n_along - 1) * pitch
    cx_clamped = np.clip(drv_cx, min_x + span / 2.0 + draw_w * 0.5, max_x - span / 2.0 - draw_w * 0.5)
    xs = [cx_clamped - span / 2.0 + i * pitch for i in range(n_along)]
    return xs, draw_w

def draw_box_blueprint(W_mm, H_mm, D_mm, t_mm, cutout_mm, od_mm, is_ported, port_style, num_ports, p_dia_mm, p_w_mm, p_h_mm, p_len_mm, drivers_per_cab, W_disp, H_disp, D_disp, t_disp, len_lbl, fill_pct=0, drv_face="Front"):
    fig_bp, (ax_f, ax_s) = plt.subplots(1, 2, figsize=(5.4, 3.3), facecolor="#0e1117")
    for ax in (ax_f, ax_s):
        ax.set_facecolor("#161b22")
        ax.set_aspect("equal")
        ax.axis("off")

    Wo, Ho, Do = W_mm + 2 * t_mm, H_mm + 2 * t_mm, D_mm + 2 * t_mm
    top_mount = drv_face.startswith("Top")

    # --- FRONT VIEW ---
    ax_f.add_patch(patches.Rectangle((0, 0), Wo, Ho, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=1))
    ax_f.add_patch(patches.Rectangle((t_mm, t_mm), W_mm, H_mm, lw=1.0, ec="#94a3b8", fc="#1e293b", zorder=2))

    port_top_y = t_mm
    if is_ported:
        if "Slot" in port_style:
            pw_draw = W_mm if "3 Shared" in port_style else min(p_w_mm, W_mm)
            ph_draw = min(p_h_mm, H_mm * 0.40)
            px = t_mm + (W_mm - pw_draw) / 2.0
            py = t_mm if ("1 Shared" in port_style or "3 Shared" in port_style) else (t_mm + H_mm * 0.08)
            port_top_y = py + ph_draw + t_mm
            ax_f.add_patch(patches.Rectangle((px - t_mm, py - t_mm), pw_draw + 2 * t_mm, ph_draw + 2 * t_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=3))
            ax_f.add_patch(patches.Rectangle((px, py), pw_draw, ph_draw, lw=1.2, ec="#facc15", fc="#eab308", alpha=0.55, zorder=4))
        else:
            pr = min(p_dia_mm / 2.0, W_mm * 0.22)
            py_c = t_mm + pr + t_mm * 0.6 + H_mm * 0.04
            port_top_y = py_c + pr + t_mm * 0.5
            pxs = np.linspace(t_mm + pr * 1.5, Wo - t_mm - pr * 1.5, num_ports) if num_ports > 1 else [Wo / 2.0]
            for px in pxs:
                ax_f.add_patch(patches.Circle((px, py_c), pr + t_mm * 0.45, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=3))
                ax_f.add_patch(patches.Circle((px, py_c), pr, lw=1.2, ec="#facc15", fc="#eab308", alpha=0.55, zorder=4))
                if "Aero" in port_style:
                    ax_f.add_patch(patches.Circle((px, py_c), pr * 1.25, lw=0.9, ec="#fde047", ls=":", fc="none", zorder=5))

    # Grid layout for drivers (Front baffle OR Top panel)
    avail_w = max(40.0, W_mm - 16.0)
    avail_other = max(40.0, (D_mm - 16.0) if top_mount else ((t_mm + H_mm) - port_top_y - 12.0))
    best_r, best_cols, best_rows = 0.0, 1, 1
    for cols in range(1, drivers_per_cab + 1):
        rows = int(np.ceil(drivers_per_cab / cols))
        max_od_w = (avail_w - (cols - 1) * 10.0) / cols
        max_od_o = (avail_other - (rows - 1) * 10.0) / rows
        r_cand = min(cutout_mm / 2.0, max_od_w * 0.46, max_od_o * 0.46)
        if r_cand > best_r:
            best_r, best_cols, best_rows = r_cand, cols, rows

    pitch_x = min(od_mm + 10.0, avail_w / max(1, best_cols))
    pitch_o = min(od_mm + 10.0, avail_other / max(1, best_rows))
    side_coords = []

    if not top_mount:
        grid_cy = port_top_y + avail_other / 2.0
        placed = 0
        for r_idx in range(best_rows):
            in_this_row = min(best_cols, drivers_per_cab - placed)
            cy = grid_cy + ((best_rows - 1) / 2.0 - r_idx) * pitch_o
            side_coords.append(cy)
            for c_idx in range(in_this_row):
                cx = (Wo / 2.0) + (c_idx - (in_this_row - 1) / 2.0) * pitch_x
                ax_f.add_patch(patches.Circle((cx, cy), best_r, lw=1.6, ec="#f97316", fc="#0f172a", zorder=4))
                placed += 1
    else:
        grid_cx_s = t_mm + D_mm / 2.0
        for r_idx in range(best_rows):
            cx_s = grid_cx_s + (r_idx - (best_rows - 1) / 2.0) * pitch_o
            side_coords.append(cx_s)

    ax_f.set_xlim(-Wo * 0.08, Wo * 1.08)
    ax_f.set_ylim(-Ho * 0.14, Ho * 1.12)
    ax_f.set_title("Front View" + (" (Port Face)" if top_mount else ""), color="#e6edf3", fontsize=9, pad=2)
    ax_f.text(Wo / 2.0, -Ho * 0.09, f"W: {W_disp:.1f}{len_lbl}  H: {H_disp:.1f}{len_lbl}", color="#94a3b8", fontsize=7.5, ha="center")

    # --- SIDE CUTAWAY VIEW ---
    ax_s.add_patch(patches.Rectangle((t_mm, t_mm), D_mm, H_mm, lw=0, fc="#1e293b", zorder=1))
    ax_s.add_patch(patches.Rectangle((0, 0), Do, t_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
    ax_s.add_patch(patches.Rectangle((0, Ho - t_mm), Do, t_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
    ax_s.add_patch(patches.Rectangle((Do - t_mm, 0), t_mm, Ho, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

    if is_ported:
        ph_draw = min(p_h_mm if "Slot" in port_style else p_dia_mm, H_mm * 0.40)
        py_s = t_mm if ("Slot" in port_style and ("1 Shared" in port_style or "3 Shared" in port_style)) else (t_mm + H_mm * 0.08)
        if py_s > t_mm:
            ax_s.add_patch(patches.Rectangle((0, t_mm), t_mm, py_s - t_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        if py_s + ph_draw < Ho - t_mm:
            ax_s.add_patch(patches.Rectangle((0, py_s + ph_draw), t_mm, (Ho - t_mm) - (py_s + ph_draw), lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

        max_straight = max(40.0, D_mm - ph_draw)
        ax_s.plot([t_mm / 2.0, t_mm / 2.0], [py_s, py_s + ph_draw], color="#facc15", ls="--", lw=1.4, zorder=5)

        if p_len_mm <= max_straight:
            straight_len = t_mm + p_len_mm
            ax_s.add_patch(patches.Rectangle((0, py_s), straight_len, ph_draw, lw=0, fc="#eab308", alpha=0.45, zorder=2))
            if py_s > t_mm:
                ax_s.add_patch(patches.Rectangle((t_mm, py_s - t_mm), p_len_mm, t_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
            ax_s.add_patch(patches.Rectangle((t_mm, py_s + ph_draw), p_len_mm, t_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        else:
            # Flush L-bend: runs all the way to the rear inner wall (t_mm + D_mm) and turns upward along the rear wall
            ax_s.add_patch(patches.Rectangle((0, py_s), t_mm + D_mm, ph_draw, lw=0, fc="#eab308", alpha=0.45, zorder=2))
            rem_len = min(p_len_mm - max_straight, max(20.0, H_mm - (py_s - t_mm) - ph_draw - ph_draw * 0.5))
            up_x = t_mm + D_mm - ph_draw
            ax_s.add_patch(patches.Rectangle((up_x, py_s + ph_draw), ph_draw, rem_len, lw=0, fc="#eab308", alpha=0.45, zorder=2))
            if py_s > t_mm:
                ax_s.add_patch(patches.Rectangle((t_mm, py_s - t_mm), D_mm, t_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
            # Inner L-corner wall stops ph_draw short of the rear wall so the throat stays open
            horiz_wall_w = max(10.0, D_mm - ph_draw)
            ax_s.add_patch(patches.Rectangle((t_mm, py_s + ph_draw), horiz_wall_w, t_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
            ax_s.add_patch(patches.Rectangle((up_x - t_mm, py_s + ph_draw), t_mm, rem_len + t_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
    else:
        ax_s.add_patch(patches.Rectangle((0, t_mm), t_mm, H_mm, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        if fill_pct > 0:
            stuff_depth = D_mm * (0.25 + 0.55 * (fill_pct / 100.0))
            stuff_x = t_mm + D_mm - stuff_depth
            ax_s.add_patch(
                patches.Rectangle((stuff_x, t_mm + 4), stuff_depth - 4, H_mm - 8, lw=1.0, ec="#a78bfa", fc="#4c1d95", alpha=0.35, hatch="...", zorder=2)
            )
            ax_s.text(stuff_x + stuff_depth / 2.0, t_mm + H_mm * 0.5, f"Polyfill\n({fill_pct}%)", color="#ddd6fe", fontsize=7.5, ha="center", va="center", zorder=3)

    if not top_mount:
        for cy in side_coords:
            ax_s.add_patch(patches.Rectangle((-3, cy - best_r), t_mm + 6, best_r * 2.0, lw=1.5, ec="#f97316", fc="#0f172a", zorder=6))
    else:
        for cx_s in side_coords:
            ax_s.add_patch(patches.Rectangle((cx_s - best_r, Ho - t_mm - 3), best_r * 2.0, t_mm + 6, lw=1.5, ec="#f97316", fc="#0f172a", zorder=6))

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

def draw_paraflex_blueprint(preset, L_ext, H_ext, W_mm, t, H_low, H_high, drv_x, tap_off, exit_sz, cutout_mm, od_mm, drivers_per_cab, len_scale, len_lbl, show_nodes=False):
    fig_pf, ax = plt.subplots(figsize=(5.4, 3.3), facecolor="#0e1117")
    ax.set_facecolor("#161b22")
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(patches.Rectangle((0, 0), L_ext, H_ext, lw=1.6, ec="#94a3b8", fc="#1e293b"))

    if preset == "Type O End-Firing":
        baffle_y = t + H_high
        y_low1 = baffle_y + t
        mid_y = y_low1 + H_low

        tap_cx = np.clip(tap_off, t + H_low * 0.6, L_ext - t - cutout_mm - H_low * 0.8)
        open_l = tap_cx - H_low / 2.0
        open_r = tap_cx + H_low / 2.0

        ax.add_patch(patches.Rectangle((0, t), open_l, H_high, lw=0, fc="#eab308", alpha=0.45))
        ax.add_patch(patches.Rectangle((open_l, t), (L_ext - t) - open_l, H_high, lw=0, fc="#ea580c", alpha=0.45))
        ax.add_patch(patches.Rectangle((t, y_low1), L_ext - 2 * t, (H_ext - t) - y_low1, lw=0, fc="#0284c7", alpha=0.35))

        ax.add_patch(patches.Rectangle((0, 0), L_ext, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((0, H_ext - t), L_ext, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((L_ext - t, 0), t, H_ext, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((0, baffle_y), t, H_ext - baffle_y, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

        if open_l > 0:
            ax.add_patch(patches.Rectangle((0, baffle_y), open_l, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((open_r, baffle_y), (L_ext - t) - open_r, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((open_r, baffle_y), t, mid_y - baffle_y + t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

        div_l = t + H_low
        div_r = L_ext - t - H_low
        if div_r > div_l + 20:
            ax.add_patch(patches.Rectangle((div_l, mid_y), div_r - div_l, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

        ax.plot([open_l, open_r], [baffle_y + t / 2.0, baffle_y + t / 2.0], color="#38bdf8", ls="--", lw=1.5, zorder=5)

        drv_xs, draw_w = _paraflex_side_positions((L_ext - t) - drv_x, drivers_per_cab, W_mm, od_mm, cutout_mm, open_r + t, L_ext - t)
        drv_cx = float(np.mean(drv_xs))
        for dx in drv_xs:
            ax.add_patch(patches.Rectangle((dx - draw_w / 2.0, baffle_y - 4), draw_w, t + 8, lw=1.6, ec="#f97316", fc="#0f172a", zorder=6))
            ax.text(dx, baffle_y + t / 2.0, "Driver", color="#ffedd5", fontsize=6.6, ha="center", va="center", fontweight="bold", zorder=7)
        if len(drv_xs) > 1:
            ax.plot([drv_cx, drv_cx], [baffle_y - 8, baffle_y + t + 8], color="#38bdf8", ls=":", lw=1.2, zorder=7)

        ax.text(open_l / 2.0, t + H_high * 0.25, f"Exit S5\n(E1={tap_off/len_scale:.0f}{len_lbl})", color="#fef08a", fontsize=7.0, ha="center", zorder=6)

        if show_nodes:
            _draw_nodes(ax, {
                "S1": (open_r + t + 14, y_low1 + H_low * 0.5), "S2": (drv_cx, y_low1 + H_low * 0.45),
                "S3": (tap_cx, y_low1 + H_low * 0.5), "J": (open_l * 0.65, t + H_high * 0.5),
                "S5": (14, t + H_high * 0.5), "S6": (L_ext - t - 16, t + H_high * 0.5),
                "S7": (drv_cx, t + H_high * 0.5), "S8": (open_r + 18, t + H_high * 0.5)
            })

    elif preset == "Type O (Standard)":
        baffle_y = t + H_high
        y_low1 = baffle_y + t
        mid_y = y_low1 + H_low

        open_l = t
        open_r = t + H_low

        exit_w = np.clip(exit_sz, 50.0, L_ext * 0.55)
        exit_cx = np.clip(t + tap_off, t + exit_w / 2.0, L_ext - t - exit_w / 2.0)
        ex_l = exit_cx - exit_w / 2.0
        ex_r = exit_cx + exit_w / 2.0

        ax.add_patch(patches.Rectangle((t, t), max(exit_w, ex_r - t), H_high, lw=0, fc="#eab308", alpha=0.45))
        ax.add_patch(patches.Rectangle((max(t + exit_w, ex_r), t), (L_ext - t) - max(t + exit_w, ex_r), H_high, lw=0, fc="#ea580c", alpha=0.45))
        ax.add_patch(patches.Rectangle((t, y_low1), L_ext - 2 * t, (H_ext - t) - y_low1, lw=0, fc="#0284c7", alpha=0.35))

        ax.add_patch(patches.Rectangle((0, H_ext - t), L_ext, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((0, 0), t, H_ext, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((L_ext - t, 0), t, H_ext, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        if ex_l > 0:
            ax.add_patch(patches.Rectangle((0, 0), ex_l, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        if ex_r < L_ext:
            ax.add_patch(patches.Rectangle((ex_r, 0), L_ext - ex_r, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

        ax.add_patch(patches.Rectangle((open_r, baffle_y), (L_ext - t) - open_r, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((open_r, baffle_y), t, mid_y - baffle_y + t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        div_r = L_ext - t - H_low
        if div_r > open_r + t + 20:
            ax.add_patch(patches.Rectangle((open_r, mid_y), div_r - open_r, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

        ax.plot([open_l, open_r], [baffle_y + t / 2.0, baffle_y + t / 2.0], color="#38bdf8", ls="--", lw=1.5, zorder=5)
        ax.plot([ex_l, ex_r], [t / 2.0, t / 2.0], color="#facc15", ls="--", lw=1.5, zorder=5)

        drv_xs, draw_w = _paraflex_side_positions((L_ext - t) - drv_x, drivers_per_cab, W_mm, od_mm, cutout_mm, open_r + t, L_ext - t)
        drv_cx = float(np.mean(drv_xs))
        for dx in drv_xs:
            ax.add_patch(patches.Rectangle((dx - draw_w / 2.0, baffle_y - 4), draw_w, t + 8, lw=1.6, ec="#f97316", fc="#0f172a", zorder=6))
            ax.text(dx, baffle_y + t / 2.0, "Driver", color="#ffedd5", fontsize=6.6, ha="center", va="center", fontweight="bold", zorder=7)
        if len(drv_xs) > 1:
            ax.plot([drv_cx, drv_cx], [baffle_y - 8, baffle_y + t + 8], color="#38bdf8", ls=":", lw=1.2, zorder=7)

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

        ax.add_patch(patches.Rectangle((t, y_bot_blue), L_ext - 2 * t, H_low, lw=0, fc="#0284c7", alpha=0.35))
        ax.add_patch(patches.Rectangle((t, y_div1), H_low, y_top_blue - y_div1, lw=0, fc="#0284c7", alpha=0.35))
        ax.add_patch(patches.Rectangle((t, y_top_blue), L_ext - 2 * t, max(10.0, (H_ext - t) - y_top_blue), lw=0, fc="#0284c7", alpha=0.35))

        ax.add_patch(patches.Rectangle((t + H_low + t, y_orange), open_r - (t + H_low + t), H_high, lw=0, fc="#ea580c", alpha=0.45))
        if open_r < L_ext:
            ax.add_patch(patches.Rectangle((open_r, y_orange), L_ext - open_r, H_high, lw=0, fc="#eab308", alpha=0.45))

        ax.add_patch(patches.Rectangle((0, 0), L_ext, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((0, H_ext - t), L_ext, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((0, 0), t, H_ext, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((L_ext - t, y_top_baffle), t, H_ext - y_top_baffle, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((L_ext - t, 0), t, y_orange, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

        ax.add_patch(patches.Rectangle((t + H_low, y_div1), t, H_high + 2 * t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((t + H_low + t, y_top_baffle), L_ext - (t + H_low + t), t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((t + H_low + t, y_div1), max(0.0, open_l - (t + H_low + t)), t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        if open_r < L_ext:
            ax.add_patch(patches.Rectangle((open_r, y_div1), L_ext - open_r, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

        ax.plot([open_l, open_r], [y_div1 + t / 2.0, y_div1 + t / 2.0], color="#38bdf8", ls="--", lw=1.5, zorder=5)

        drv_xs, draw_w = _paraflex_side_positions(t + H_low + t + drv_x, drivers_per_cab, W_mm, od_mm, cutout_mm, t + H_low + t, L_ext - t)
        drv_cx = float(np.mean(drv_xs))
        for dx in drv_xs:
            ax.add_patch(patches.Rectangle((dx - draw_w / 2.0, y_top_baffle - 4), draw_w, t + 8, lw=1.6, ec="#f97316", fc="#0f172a", zorder=6))
            ax.text(dx, y_top_baffle + t / 2.0, "Driver", color="#ffedd5", fontsize=6.6, ha="center", va="center", fontweight="bold", zorder=7)
        if len(drv_xs) > 1:
            ax.plot([drv_cx, drv_cx], [y_top_baffle - 8, y_top_baffle + t + 8], color="#38bdf8", ls=":", lw=1.2, zorder=7)

        if open_r < L_ext:
            ax.text((open_r + L_ext) / 2.0, y_orange + H_high * 0.25, f"Exit S5\n(E1={tap_off/len_scale:.0f}{len_lbl})", color="#fef08a", fontsize=7.0, ha="center", zorder=6)

        if show_nodes:
            _draw_nodes(ax, {
                "S1": (L_ext - t - 16, y_top_blue + H_low * 0.5), "S2": (drv_cx, y_top_blue + H_low * 0.4),
                "S3": (tap_cx, y_bot_blue + H_low * 0.5), "J": ((open_r + L_ext) * 0.5, y_orange + H_high * 0.5),
                "S5": (L_ext - 12, y_orange + H_high * 0.5), "S6": (t + H_low + t + 16, y_orange + H_high * 0.5),
                "S7": (drv_cx, y_orange + H_high * 0.5), "S8": (open_l - 25, y_orange + H_high * 0.5)
            })

    else:  # Type A (Single-Driver Default Layout Preserved)
        baffle_y = t + H_high
        open_r = L_ext - t
        open_l = open_r - H_low

        exit_w = np.clip(exit_sz, 50.0, L_ext * 0.55)
        exit_cx = np.clip(t + tap_off, t + exit_w / 2.0, L_ext - t - exit_w / 2.0)
        ex_l = exit_cx - exit_w / 2.0
        ex_r = exit_cx + exit_w / 2.0

        ax.add_patch(patches.Rectangle((t, t), max(0.0, ex_l - t), H_high, lw=0, fc="#ea580c", alpha=0.45))
        ax.add_patch(patches.Rectangle((ex_l, t), (L_ext - t) - ex_l, H_high, lw=0, fc="#eab308", alpha=0.45))
        ax.add_patch(patches.Rectangle((t, baffle_y + t), L_ext - 2 * t, max(20.0, (H_ext - t) - (baffle_y + t)), lw=0, fc="#0284c7", alpha=0.35))

        ax.add_patch(patches.Rectangle((0, H_ext - t), L_ext, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((0, 0), t, H_ext, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((L_ext - t, 0), t, H_ext, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        if ex_l > 0:
            ax.add_patch(patches.Rectangle((0, 0), ex_l, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        if ex_r < L_ext:
            ax.add_patch(patches.Rectangle((ex_r, 0), L_ext - ex_r, t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

        ax.add_patch(patches.Rectangle((t, baffle_y), max(40.0, open_l - t), t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

        rem_h = max(60.0, (H_ext - t) - (baffle_y + t) - 2 * t)
        pass_h = rem_h / 3.0
        y_div1 = baffle_y + t + pass_h
        y_div2 = y_div1 + t + pass_h

        ax.add_patch(patches.Rectangle((open_l - t, baffle_y), t, (y_div2 + t) - baffle_y, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((t, y_div1), max(30.0, (open_l - t - H_low) - t), t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))
        ax.add_patch(patches.Rectangle((t + H_low, y_div2), max(30.0, (open_l - t) - (t + H_low)), t, lw=1.0, ec="#94a3b8", fc="#64748b", zorder=4))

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
