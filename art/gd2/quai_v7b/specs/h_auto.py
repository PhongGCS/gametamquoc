"""
Dựng nhanh dict hướng cho quái người H (quai_v6) từ vài mốc toạ độ ảnh gốc (thay vì gõ tay từng đa giác).
down/up:  L = {feet:(x,y), neck:(nys, ny, cxl, cxr), body_y, head_y,
               al:(x_out, x_in_top, x_in_mid, x_in_bot, y_top, y_mid, y_bot), ar:(... đối xứng, x_out ở phải),
               sl:(x,y), sr:(x,y), hand:(x,y) [tay cầm], hip_y, crotch_x, lx:(x0,x1)}
side: tự viết poly arm_n/head; legs qua leg_b/leg_f rect.
Phụ kiện (khiên…): extra=[part,...], extra_bones={name:(parent,(x,y))}.
"""


def _inp(poly):
    return {"poly": poly, "inpaint": True}


def front(d, src, L, H, wpn, w_h, w_grip, dt, extra=(), extra_bones=None, wflip=None):
    fx, fy = L["feet"]
    nys, ny, cxl, cxr = L["neck"]
    hold, other = ("arm_l", "arm_r") if d == "down" else ("arm_r", "arm_l")
    sl, sr = L["sl"], L["sr"]
    bones = {
        "root": (None, (fx, fy)),
        "body": ("root", (fx, L.get("body_y", L["hip_y"] - 20))),
        "head": ("body", (fx, L.get("head_y", ny - 15))),
        "arm_l": ("body", sl), "arm_r": ("body", sr),
        "weapon": (hold, L["hand"]),
        "leg_l": ("root", ((L["lx"][0] + L["crotch_x"]) // 2, L["hip_y"])),
        "leg_r": ("root", ((L["lx"][1] + L["crotch_x"]) // 2, L["hip_y"])),
    }
    if extra_bones:
        bones.update(extra_bones)
    xo, xt, xm, xb, yt, ym, yb = L["al"]
    arm_l = [(xo, yt), (xt, yt), (xm, ym), (xb, yb), (xo, yb)]
    xo2, xt2, xm2, xb2, yt2, ym2, yb2 = L["ar"]
    arm_r = [(xt2, yt2), (xo2, yt2), (xo2, yb2), (xb2, yb2), (xm2, ym2)]
    hy, cx = L["hip_y"], L["crotch_x"]
    l0, l1 = L["lx"]
    W = 2000
    head = [(0, 0), (W, 0), (W, nys), (cxr, nys), (cxr, ny), (cxl, ny), (cxl, nys), (0, nys)]
    head = L.get("head_poly", head)
    parts = [
        {"name": "head", "bone": "head", "z": 7, "poly": head},
        {"name": "arm_l", "bone": "arm_l", "z": 3, "poly": arm_l,
         "fills": [_inp([(xt - 15, yt - 25), (xt + 30, yt - 25), (xt + 30, yt + 70), (xt - 5, yt + 70)])]},
        {"name": "arm_r", "bone": "arm_r", "z": 3, "poly": arm_r,
         "fills": [_inp([(xt2 - 30, yt2 - 25), (xt2 + 15, yt2 - 25), (xt2 + 5, yt2 + 70), (xt2 - 30, yt2 + 70)])]},
        {"name": "leg_l", "bone": "leg_l", "z": 1, "poly": [(l0, hy), (cx, hy), (cx, fy + 12), (l0, fy + 12)],
         "fills": [_inp([(l0 + 20, hy - 45), (cx - 4, hy - 45), (cx - 4, hy + 10), (l0 + 20, hy + 10)])]},
        {"name": "leg_r", "bone": "leg_r", "z": 1, "poly": [(cx, hy), (l1, hy), (l1, fy + 12), (cx, fy + 12)],
         "fills": [_inp([(cx + 4, hy - 45), (l1 - 20, hy - 45), (l1 - 20, hy + 10), (cx + 4, hy + 10)])]},
        {"name": "torso", "bone": "body", "z": 5, "poly": None,
         "fills": [_inp(p) for p in L.get("torso_fill", [[(cxl - 10, nys - 40), (cxr + 10, nys - 40),
                                                            (cxr + 10, ny + 35), (cxl - 10, ny + 35)]])]},
    ]
    if wpn:
        w = {"name": "weapon", "bone": "weapon", "z": 2, "image": wpn, "height_frac": w_h, "grip_frac": w_grip,
             "bake_rot": dt}
        if (d == "up") if wflip is None else wflip:
            w["flip"] = True
        parts.append(w)
    parts += list(extra)
    out = 1 if d == "down" else -1
    return {"src": src, "feet_x": fx, "height_px": H, "bones": bones, "parts": parts,
            "role": {"dir": d, "hold": hold, "other": other, "out": out,
                     "legs": ("leg_l", "leg_r") if d == "down" else ("leg_r", "leg_l"), "dtilt": dt}}


def side(src, L, H, wpn, w_h, w_grip, st, extra=(), extra_bones=None, **role_kw):
    """L = {feet:(x,y), body_y, head:(bx,by), head_poly, sh:(x,y), arm_poly, hand:(x,y), hip_y, split_x,
            lb:(x0,x1, foot_x1) [chân sau], lf:(x0,x1) [chân trước], torso_fill:[poly,...]}"""
    fx, fy = L["feet"]
    hy, sx = L["hip_y"], L["split_x"]
    b0, b1 = L["lb"]
    f0, f1 = L["lf"]
    bones = {
        "root": (None, (fx, fy)),
        "body": ("root", (fx, L.get("body_y", hy + 40))),
        "head": ("body", L["head"]),
        "arm_f": ("body", (L["sh"][0] - 8, L["sh"][1])),
        "arm_n": ("body", L["sh"]),
        "weapon": ("arm_n", L["hand"]),
        "leg_b": ("root", ((b0 + sx) // 2, hy)),
        "leg_f": ("root", ((sx + f1) // 2, hy)),
    }
    if extra_bones:
        bones.update(extra_bones)
    parts = [
        {"name": "head", "bone": "head", "z": 8, "poly": L["head_poly"]},
        {"name": "arm_n", "bone": "arm_n", "z": 6, "poly": L["arm_poly"]},
        {"name": "leg_b", "bone": "leg_b", "z": 2, "poly": [(b0, hy), (sx, hy), (sx, fy + 12), (b0, fy + 12)]
         if not L.get("lb_poly") else L["lb_poly"],
         "fills": [_inp([(b0 + 15, hy - 40), (sx, hy - 40), (sx, hy + 8), (b0 + 15, hy + 8)])]},
        {"name": "leg_f", "bone": "leg_f", "z": 1, "poly": [(sx, hy), (f1, hy), (f1, fy + 12), (sx, fy + 12)]
         if not L.get("lf_poly") else L["lf_poly"],
         "fills": [_inp([(sx, hy - 40), (f1 - 15, hy - 40), (f1 - 15, hy + 8), (sx, hy + 8)])]},
        {"name": "torso", "bone": "body", "z": 3, "poly": None, "fills": [_inp(p) for p in L["torso_fill"]]},
        {"name": "arm_f", "bone": "arm_f", "z": 0, "copy_of": "arm_n", "darken": 0.72},
    ]
    if wpn:
        parts.append({"name": "weapon", "bone": "weapon", "z": 7, "image": wpn, "height_frac": w_h,
                      "grip_frac": w_grip, "bake_rot": st})
    parts += list(extra)
    role = {"dir": "side", "hold": "arm_n", "other": "arm_f", "out": 1, "legs": ("leg_f", "leg_b"),
            "tilt": st, "die_lift": 30}
    role.update(role_kw)
    return {"src": src, "feet_x": fx, "height_px": H, "bones": bones, "parts": parts, "role": role}
