// ============================================================
//  BLACK HOLE Plymouth Theme - blackhole.script
//  Module: script
//  Author: Generated for Fedora Linux
//  Description: Animated 3D-style black hole with accretion disk,
//               star field, golden jets, and progress ring.
// ============================================================

// ─────────────────────────────────────────────
//  SCREEN & TIME GLOBALS
// ─────────────────────────────────────────────
screen_width  = Window.GetWidth();
screen_height = Window.GetHeight();
cx            = screen_width  / 2;   // center X
cy            = screen_height / 2;   // center Y
time_elapsed  = 0.0;                 // global clock (seconds)
boot_progress = 0.0;                 // 0.0 → 1.0

// ─────────────────────────────────────────────
//  MATH HELPERS
// ─────────────────────────────────────────────
fun Clamp(v, lo, hi) {
    if (v < lo) return lo;
    if (v > hi) return hi;
    return v;
}

fun Lerp(a, b, t) {
    return a + (b - a) * t;
}

// Smooth ease-in-out (cubic)
fun SmoothStep(t) {
    t = Clamp(t, 0, 1);
    return t * t * (3.0 - 2.0 * t);
}

// ─────────────────────────────────────────────
//  BACKGROUND — deep space gradient
// ─────────────────────────────────────────────
bg_sprite = Sprite();
bg_sprite.SetZ(-200);

fun BuildBackground() {
    img = Image(screen_width, screen_height);
    for (y = 0; y < screen_height; y++) {
        // Deep blue-black gradient top→bottom
        r_top = 0;   g_top = 0;   b_top = 8;
        r_bot = 5;   g_bot = 0;   b_bot = 30;
        t = y / screen_height;
        r = Math.Int(Lerp(r_top, r_bot, t));
        g = Math.Int(Lerp(g_top, g_bot, t));
        b = Math.Int(Lerp(b_top, b_bot, t));
        for (x = 0; x < screen_width; x++) {
            img.DrawPixel(x, y, r / 255, g / 255, b / 255, 1.0);
        }
    }
    return img;
}
bg_sprite.SetImage(BuildBackground());
bg_sprite.SetX(0);
bg_sprite.SetY(0);

// ─────────────────────────────────────────────
//  STAR FIELD — randomly placed glowing dots
// ─────────────────────────────────────────────
star_count = 180;
stars      = [];  // each: {sprite, base_x, base_y, phase, size, brightness}

fun MakeStar(index) {
    s = [];
    // Pseudo-random positions spread across screen
    s["x"]          = Math.Int((index * 137 + 53)  % screen_width);
    s["y"]          = Math.Int((index * 179 + 97)  % screen_height);
    s["phase"]      = (index * 0.37) % (2 * Math.Pi);
    s["size"]       = 1 + Math.Int(index % 3);          // 1, 2 or 3 px
    s["brightness"] = 0.4 + ((index * 73) % 100) / 160.0;

    img = Image(s["size"] + 2, s["size"] + 2);
    r_col = 200 + Math.Int((index * 11) % 55);
    g_col = 200 + Math.Int((index * 17) % 55);
    b_col = 255;
    img.DrawPixel(1, 1, r_col/255, g_col/255, b_col/255, s["brightness"]);

    sp = Sprite();
    sp.SetImage(img);
    sp.SetX(s["x"]);
    sp.SetY(s["y"]);
    sp.SetZ(-100);
    s["sprite"] = sp;
    return s;
}

for (i = 0; i < star_count; i++) {
    stars[i] = MakeStar(i);
}

fun AnimateStars(t) {
    for (i = 0; i < star_count; i++) {
        s    = stars[i];
        glow = s["brightness"] * (0.6 + 0.4 * Math.Sin(t * 1.2 + s["phase"]));
        s["sprite"].SetOpacity(glow);
    }
}

// ─────────────────────────────────────────────
//  ACCRETION DISK — drawn as concentric arcs
//  We build a PNG-equivalent image each frame
//  by compositing layered ellipses via sprites.
// ─────────────────────────────────────────────

// Disk parameters (proportional to screen size)
disk_rx_base = screen_width  * 0.30;  // horizontal radius
disk_ry_base = screen_height * 0.09;  // vertical radius (perspective flatten)
disk_cx      = cx - screen_width * 0.04;
disk_cy      = cy + screen_height * 0.04;

// We use 6 ring sprites in different colors/sizes
disk_rings = [];
disk_colors = [
    // {r, g, b, alpha, rx_scale, ry_scale, z}
    [0.1,  0.3,  1.0,  0.55,  1.00, 1.00, 10],  // outer blue
    [0.3,  0.1,  0.9,  0.50,  0.92, 0.92, 11],  // violet
    [0.6,  0.2,  1.0,  0.45,  0.82, 0.82, 12],  // purple
    [1.0,  0.7,  0.0,  0.60,  0.70, 0.70, 13],  // gold inner
    [1.0,  0.9,  0.3,  0.50,  0.60, 0.60, 14],  // bright gold
    [0.8,  0.95, 1.0,  0.75,  0.50, 0.50, 15],  // white-blue core
];

fun DrawEllipseRing(rx, ry, col_r, col_g, col_b, alpha, thickness) {
    // Build a small image large enough to contain the ellipse
    w = Math.Int(rx * 2 + thickness * 4 + 8);
    h = Math.Int(ry * 2 + thickness * 4 + 8);
    img = Image(w, h);
    ex = w / 2;
    ey = h / 2;

    steps = 720;
    for (step = 0; step < steps; step++) {
        angle = (step / steps) * 2 * Math.Pi;
        px = ex + rx * Math.Cos(angle);
        py = ey + ry * Math.Sin(angle);

        // Anti-alias: draw a soft disc around each point
        for (dx = -thickness; dx <= thickness; dx++) {
            for (dy = -thickness; dy <= thickness; dy++) {
                dist = Math.Sqrt(dx * dx + dy * dy);
                if (dist <= thickness) {
                    fade = 1.0 - (dist / thickness);
                    ix = Math.Int(px + dx);
                    iy = Math.Int(py + dy);
                    if (ix >= 0 && ix < w && iy >= 0 && iy < h) {
                        img.DrawPixel(ix, iy, col_r, col_g, col_b, alpha * fade);
                    }
                }
            }
        }
    }
    return img;
}

// Build ring sprites (done once at init)
fun InitDiskRings() {
    for (i = 0; i < 6; i++) {
        c  = disk_colors[i];
        rx = Math.Int(disk_rx_base * c[4]);
        ry = Math.Int(disk_ry_base * c[5]);
        th = 2 + Math.Int(i % 3);

        img = DrawEllipseRing(rx, ry, c[0], c[1], c[2], c[3], th);
        sp  = Sprite();
        sp.SetImage(img);
        sp.SetX(Math.Int(disk_cx - rx - th * 2 - 4));
        sp.SetY(Math.Int(disk_cy - ry - th * 2 - 4));
        sp.SetZ(c[6]);
        sp.SetOpacity(0.0);  // hidden until fade-in
        disk_rings[i] = [];
        disk_rings[i]["sprite"] = sp;
        disk_rings[i]["base_opacity"] = c[3];
        disk_rings[i]["phase"]        = i * 0.4;
    }
}

InitDiskRings();

fun AnimateDiskRings(t, global_fade) {
    for (i = 0; i < 6; i++) {
        r      = disk_rings[i];
        pulse  = 0.75 + 0.25 * Math.Sin(t * 0.9 + r["phase"]);
        op     = r["base_opacity"] * pulse * global_fade;
        r["sprite"].SetOpacity(Clamp(op, 0, 1));
    }
}

// ─────────────────────────────────────────────
//  BLACK HOLE CORE — central dark sphere
// ─────────────────────────────────────────────
bh_radius = Math.Int(screen_height * 0.13);

fun DrawBlackHoleCore(radius) {
    sz  = radius * 2 + 40;
    img = Image(sz, sz);
    ex  = sz / 2;
    ey  = sz / 2;

    // Glow halo around the void
    for (y = 0; y < sz; y++) {
        for (x = 0; x < sz; x++) {
            dx = x - ex;
            dy = y - ey;
            d  = Math.Sqrt(dx * dx + dy * dy);

            if (d <= radius) {
                // Pure void — black
                img.DrawPixel(x, y, 0, 0, 0, 1.0);
            } else if (d <= radius + 20) {
                // Glow rim: blue-violet
                t_rim = (d - radius) / 20.0;
                r_p   = Lerp(0.3, 0.0, t_rim);
                g_p   = Lerp(0.1, 0.0, t_rim);
                b_p   = Lerp(1.0, 0.0, t_rim);
                a_p   = Lerp(0.9, 0.0, t_rim);
                img.DrawPixel(x, y, r_p, g_p, b_p, a_p);
            }
        }
    }
    return img;
}

bh_sprite = Sprite();
bh_sprite.SetImage(DrawBlackHoleCore(bh_radius));
bh_sprite.SetX(Math.Int(disk_cx - bh_radius - 20));
bh_sprite.SetY(Math.Int(disk_cy - bh_radius - 20));
bh_sprite.SetZ(50);
bh_sprite.SetOpacity(0.0);

// ─────────────────────────────────────────────
//  GOLDEN JETS — perspective beams bottom-right
// ─────────────────────────────────────────────
jet_count  = 4;
jet_sprites = [];

fun DrawJetBeam(length, thickness, r, g, b, angle_rad) {
    w = Math.Int(length);
    h = Math.Int(thickness * 3 + 4);
    img = Image(w, h);
    mid = h / 2;

    for (x = 0; x < w; x++) {
        fade_len   = 1.0 - (x / w);             // brighter at origin
        fade_len   = fade_len * fade_len;
        for (dy = -thickness; dy <= thickness; dy++) {
            dist  = Math.Abs(dy) / thickness;
            alpha = (1.0 - dist) * fade_len * 0.85;
            py    = mid + dy;
            if (py >= 0 && py < h) {
                img.DrawPixel(x, py, r, g, b, alpha);
            }
        }
    }
    return img;
}

jet_params = [
    // {length_ratio, thickness, r, g, b, angle_deg, x_offset_ratio, y_offset_ratio}
    [0.55, 4, 1.0, 0.85, 0.1, -28, 0.08,  0.18],
    [0.48, 3, 1.0, 0.70, 0.0, -22, 0.10,  0.22],
    [0.40, 2, 1.0, 0.60, 0.0, -15, 0.12,  0.27],
    [0.32, 2, 1.0, 0.95, 0.4, -35, 0.06,  0.14],
];

fun InitJets() {
    for (i = 0; i < jet_count; i++) {
        p   = jet_params[i];
        len = Math.Int(screen_width * p[0]);
        th  = p[1];
        ang = p[5] * Math.Pi / 180.0;
        img = DrawJetBeam(len, th, p[2], p[3], p[4], ang);
        sp  = Sprite();
        sp.SetImage(img);
        // Position in bottom-right quadrant
        ox = cx + screen_width  * p[6];
        oy = cy + screen_height * p[7];
        sp.SetX(Math.Int(ox));
        sp.SetY(Math.Int(oy));
        sp.SetZ(20 + i);
        sp.SetOpacity(0.0);
        jet_sprites[i] = [];
        jet_sprites[i]["sprite"] = sp;
        jet_sprites[i]["phase"]  = i * 0.55;
    }
}
InitJets();

fun AnimateJets(t, global_fade) {
    for (i = 0; i < jet_count; i++) {
        j     = jet_sprites[i];
        pulse = 0.7 + 0.3 * Math.Sin(t * 1.5 + j["phase"]);
        j["sprite"].SetOpacity(pulse * global_fade);
    }
}

// ─────────────────────────────────────────────
//  LENS FLARES / SPARKLES on the disk
// ─────────────────────────────────────────────
flare_count   = 5;
flare_sprites = [];

fun DrawFlare(size) {
    img = Image(size, size);
    c   = size / 2;
    for (y = 0; y < size; y++) {
        for (x = 0; x < size; x++) {
            dx = x - c;
            dy = y - c;
            d  = Math.Sqrt(dx * dx + dy * dy);
            // Star cross pattern
            cross = (Math.Abs(dx) < 1.5 || Math.Abs(dy) < 1.5) ? 1 : 0;
            if (d < size / 2 || cross) {
                alpha = cross ? Lerp(1.0, 0.0, d / size) : 0;
                glow  = Math.Max(0, 1.0 - d / (size / 2));
                img.DrawPixel(x, y, 1.0, 0.97, 0.7, alpha + glow * 0.6);
            }
        }
    }
    return img;
}

flare_positions = [
    // {disk_angle_ratio, disk_rx_ratio, disk_ry_ratio, size}
    [0.18, 0.98, 0.98, 16],
    [0.72, 0.85, 0.85, 10],
    [0.45, 0.62, 0.62, 8],
    [0.91, 0.95, 0.95, 12],
    [0.33, 0.75, 0.75, 7],
];

fun InitFlares() {
    for (i = 0; i < flare_count; i++) {
        p     = flare_positions[i];
        angle = p[0] * 2 * Math.Pi;
        rx    = disk_rx_base * p[1];
        ry    = disk_ry_base * p[2];
        fx    = disk_cx + rx * Math.Cos(angle);
        fy    = disk_cy + ry * Math.Sin(angle);
        sz    = p[3];

        img = DrawFlare(sz);
        sp  = Sprite();
        sp.SetImage(img);
        sp.SetX(Math.Int(fx - sz / 2));
        sp.SetY(Math.Int(fy - sz / 2));
        sp.SetZ(80);
        sp.SetOpacity(0.0);
        flare_sprites[i] = [];
        flare_sprites[i]["sprite"] = sp;
        flare_sprites[i]["phase"]  = i * 1.1;
        flare_sprites[i]["speed"]  = 0.8 + i * 0.15;
    }
}
InitFlares();

fun AnimateFlares(t, global_fade) {
    for (i = 0; i < flare_count; i++) {
        f     = flare_sprites[i];
        glow  = 0.4 + 0.6 * Math.Abs(Math.Sin(t * f["speed"] + f["phase"]));
        f["sprite"].SetOpacity(glow * global_fade);
    }
}

// ─────────────────────────────────────────────
//  PROGRESS ARC — glowing arc around the disk
// ─────────────────────────────────────────────
progress_rx = Math.Int(disk_rx_base * 1.08);
progress_ry = Math.Int(disk_ry_base * 1.08);

fun DrawProgressArc(progress) {
    w   = Math.Int(progress_rx * 2 + 24);
    h   = Math.Int(progress_ry * 2 + 24);
    img = Image(w, h);
    ex  = w / 2;
    ey  = h / 2;

    steps     = Math.Int(720 * progress);
    start_ang = -Math.Pi / 2;  // start at top

    for (step = 0; step < steps; step++) {
        angle = start_ang + (step / 720.0) * 2 * Math.Pi;
        px    = ex + progress_rx * Math.Cos(angle);
        py    = ey + progress_ry * Math.Sin(angle);
        t_col = step / Math.Max(1, steps);

        // Color transition: blue (start) → gold (end)
        r_c = Lerp(0.1, 1.0, t_col);
        g_c = Lerp(0.4, 0.85, t_col);
        b_c = Lerp(1.0, 0.0, t_col);

        for (dx = -3; dx <= 3; dx++) {
            for (dy = -3; dy <= 3; dy++) {
                d  = Math.Sqrt(dx * dx + dy * dy);
                if (d <= 3) {
                    fade = 1.0 - (d / 3.0);
                    ix   = Math.Int(px + dx);
                    iy   = Math.Int(py + dy);
                    if (ix >= 0 && ix < w && iy >= 0 && iy < h) {
                        img.DrawPixel(ix, iy, r_c, g_c, b_c, 0.9 * fade);
                    }
                }
            }
        }
    }
    return img;
}

progress_sprite = Sprite();
progress_sprite.SetZ(90);
progress_sprite.SetOpacity(0.0);
last_progress = -1.0;

fun UpdateProgressArc(prog, fade) {
    // Redraw only when progress changes significantly
    if (Math.Abs(prog - last_progress) > 0.01) {
        img = DrawProgressArc(prog);
        progress_sprite.SetImage(img);
        progress_sprite.SetX(Math.Int(disk_cx - progress_rx - 12));
        progress_sprite.SetY(Math.Int(disk_cy - progress_ry - 12));
        last_progress = prog;
    }
    progress_sprite.SetOpacity(Clamp(fade * 0.95, 0, 1));
}

// ─────────────────────────────────────────────
//  FADE OVERLAY — for entrance/exit transitions
// ─────────────────────────────────────────────
overlay = Sprite();
overlay_img = Image(screen_width, screen_height);
for (oy2 = 0; oy2 < screen_height; oy2++) {
    for (ox2 = 0; ox2 < screen_width; ox2++) {
        overlay_img.DrawPixel(ox2, oy2, 0, 0, 0, 1.0);
    }
}
overlay.SetImage(overlay_img);
overlay.SetX(0);
overlay.SetY(0);
overlay.SetZ(500);
overlay.SetOpacity(1.0);  // starts opaque (fades out)

// ─────────────────────────────────────────────
//  BOOT PROGRESS CALLBACK
// ─────────────────────────────────────────────
Plymouth.SetBootProgressFunction(
    fun (duration, progress) {
        boot_progress = progress;
    }
);

// ─────────────────────────────────────────────
//  MAIN UPDATE LOOP
// ─────────────────────────────────────────────
Plymouth.SetUpdateFunction(
    fun (time_s) {
        time_elapsed = time_s;

        // ── Phase 1: Fade-in (0 → 2.5s) ──────────────
        fade_in_dur = 2.5;
        global_fade = SmoothStep(Clamp(time_s / fade_in_dur, 0, 1));

        // Overlay fades OUT during fade-in
        overlay.SetOpacity(Clamp(1.0 - global_fade, 0, 1));

        // ── Animate scene elements ────────────────────
        AnimateStars(time_s);
        AnimateDiskRings(time_s, global_fade);
        AnimateJets(time_s, global_fade * 0.85);
        AnimateFlares(time_s, global_fade);

        bh_sprite.SetOpacity(global_fade);

        // ── Progress arc ──────────────────────────────
        prog_fade = SmoothStep(Clamp((time_s - 1.0) / 1.5, 0, 1)) * global_fade;
        UpdateProgressArc(boot_progress, prog_fade);

        // ── Gentle disk wobble (camera sway effect) ───
        wobble_x = Math.Sin(time_s * 0.3) * (screen_width  * 0.005);
        wobble_y = Math.Cos(time_s * 0.2) * (screen_height * 0.003);
        for (i = 0; i < 6; i++) {
            sp = disk_rings[i]["sprite"];
            sp.SetX(sp.GetX() + wobble_x * 0.1);
            sp.SetY(sp.GetY() + wobble_y * 0.1);
        }
    }
);

// ─────────────────────────────────────────────
//  EXIT — zoom into vortex then fade to black
// ─────────────────────────────────────────────
Plymouth.SetQuitFunction(
    fun () {
        // Fade all elements to black quickly
        overlay.SetOpacity(1.0);
        for (i = 0; i < 6; i++) {
            disk_rings[i]["sprite"].SetOpacity(0.0);
        }
        for (i = 0; i < jet_count; i++) {
            jet_sprites[i]["sprite"].SetOpacity(0.0);
        }
        for (i = 0; i < flare_count; i++) {
            flare_sprites[i]["sprite"].SetOpacity(0.0);
        }
        bh_sprite.SetOpacity(0.0);
        progress_sprite.SetOpacity(0.0);
    }
);

// ─────────────────────────────────────────────
//  PASSWORD DIALOG (if disk encryption prompt)
// ─────────────────────────────────────────────
Plymouth.SetDisplayPasswordFunction(
    fun (prompt, bullets) {
        // Minimal password indicator overlaid on scene
        // (handled by Plymouth's built-in text renderer)
    }
);
