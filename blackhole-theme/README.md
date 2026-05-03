# 🌌 Black Hole — Plymouth Boot Theme

> *A cinematic 3D-style black hole animation for your Linux boot screen.*
> Inspired by anime sci-fi aesthetics — accretion disk, golden relativistic jets, glowing star field.

![Preview banner](preview.gif)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| **3D-style accretion disk** | 6 concentric elliptic rings in blue, violet, purple, and gold with glow bloom |
| **Void core** | Realistic dark center with blue-violet gravitational lensing rim |
| **Golden relativistic jets** | 4 perspective beams emanating in the lower-right quadrant |
| **Star field** | 180+ procedural stars with independent twinkle animations |
| **Lens flares / sparkles** | 5 animated 4-point star sparkles on the disk rim |
| **Progress arc** | Elliptic arc around the disk that fills blue → gold as boot progresses |
| **Smooth fade-in / fade-out** | Cubic ease-in on scene entry, hard cut on exit |
| **Python frame generator** | Optional PNG frame sequence for even richer animations |

---

## 📦 Requirements

### Runtime
- Linux with Plymouth installed
- GRUB (recommended) or systemd-boot
- Fedora 38+ / RHEL 9+ / any `dracut`-based distro

### For frame generation (optional)
```
Python >= 3.9
Pillow >= 10.0
NumPy >= 1.24
```

---

## 🚀 Quick Install (Fedora)

### 1. Clone the repository
```bash
git clone https://github.com/your-username/blackhole-plymouth.git
cd blackhole-plymouth
```

### 2. (Optional) Generate animation frames
```bash
# Install Python deps
pip install Pillow numpy

# Generate 6 seconds of frames at 1080p / 30 fps
python3 generate_frames.py --width 1920 --height 1080 --fps 30 --duration 6

# Lower-res option for older hardware
python3 generate_frames.py --width 1280 --height 720 --fps 24 --duration 4
```

### 3. Install the theme
```bash
# Make install script executable
chmod +x install.sh

# Install (requires root)
sudo ./install.sh
```

### 4. Reboot and enjoy 🚀
```bash
sudo reboot
```

---

## 🛠️ Manual Installation (Step by Step)

```bash
# 1. Install Plymouth if not present
sudo dnf install -y plymouth plymouth-core-libs

# 2. Create theme directory
sudo mkdir -p /usr/share/plymouth/themes/blackhole

# 3. Copy theme files
sudo cp blackhole.plymouth  /usr/share/plymouth/themes/blackhole/
sudo cp blackhole.script    /usr/share/plymouth/themes/blackhole/

# 4. (Optional) Copy generated frames
sudo cp -r frames/ /usr/share/plymouth/themes/blackhole/images/

# 5. Set as default theme
sudo plymouth-set-default-theme -R blackhole

# 6. Rebuild initramfs
sudo dracut --force

# 7. Reboot
sudo reboot
```

---

## 🔍 Preview Without Rebooting

```bash
# Method 1: plymouth test mode (simplest)
sudo plymouthd --no-daemon --debug &
sudo plymouth --show-splash
sleep 8
sudo plymouth quit

# Method 2: simulate boot progress
sudo plymouthd --no-daemon &
sudo plymouth --show-splash
for i in $(seq 0 10 100); do
    sudo plymouth --update-boot-mode=updates
    sleep 0.5
done
sudo plymouth quit
```

---

## 🎨 Customization

### Adjust disk size and position
Open `blackhole.script` and edit the constants near the top:

```javascript
disk_rx_base = screen_width  * 0.30;  // ← increase for wider disk
disk_ry_base = screen_height * 0.09;  // ← increase for less flat disk
disk_cx      = cx - screen_width * 0.04;  // ← shift disk left/right
disk_cy      = cy + screen_height * 0.04; // ← shift disk up/down
```

### Change animation speed
```javascript
// In AnimateDiskRings — the 0.9 controls pulsation speed
pulse = 0.75 + 0.25 * Math.Sin(t * 0.9 + r["phase"]);

// In AnimateJets — the 1.5 controls beam shimmer speed  
pulse = 0.7 + 0.3 * Math.Sin(t * 1.5 + j["phase"]);
```

### Change progress arc colors
Find `DrawProgressArc` in `blackhole.script`:
```javascript
// Gradient: blue start → gold end
r_c = Lerp(0.1, 1.0, t_col);   // ← change end color (R)
g_c = Lerp(0.4, 0.85, t_col);  // ← change end color (G)
b_c = Lerp(1.0, 0.0, t_col);   // ← change end color (B)
```

### Generate frames at custom resolution
```bash
python3 generate_frames.py \
    --width   2560 \
    --height  1440 \
    --fps     60   \
    --duration 8   \
    --blur         \
    --output frames_4k/
```

---

## ❌ Uninstall

```bash
sudo ./install.sh --remove
```

Or manually:
```bash
sudo plymouth-set-default-theme -R bgrt
sudo rm -rf /usr/share/plymouth/themes/blackhole
sudo dracut --force
```

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Theme not showing after reboot | Run `sudo dracut --force` and reboot again |
| Black screen on boot | Check `/var/log/plymouth/debug.log` or add `plymouth.debug` to kernel cmdline |
| Wrong resolution | Verify your GRUB resolution: `GRUB_GFXMODE=1920x1080x32` in `/etc/default/grub` then `sudo grub2-mkconfig -o /boot/grub2/grub.cfg` |
| Plymouth not installed | `sudo dnf install -y plymouth plymouth-core-libs dracut-plymouth` |
| UEFI boot (Fedora) | `sudo grub2-mkconfig -o /boot/efi/EFI/fedora/grub.cfg` |
| Script errors | Run `sudo plymouthd --no-daemon --debug 2>&1 \| grep -i error` |

### Enabling Plymouth verbose debug
Add these to `/etc/default/grub` → `GRUB_CMDLINE_LINUX`:
```
plymouth.debug rhgb
```
Then rebuild GRUB:
```bash
sudo grub2-mkconfig -o /boot/grub2/grub.cfg
```

---

## 📁 Project Structure

```
blackhole-plymouth/
├── blackhole.plymouth     # Theme descriptor (Plymouth reads this)
├── blackhole.script       # Main animation script (Plymouth script module)
├── generate_frames.py     # Python PNG frame generator (optional)
├── install.sh             # Bash installer/uninstaller for Fedora
├── frames/                # Generated PNG frames (auto-created by generate_frames.py)
│   ├── frame_0000.png
│   ├── frame_0001.png
│   └── …
├── images/                # Static assets (optional overrides)
└── README.md              # This file
```

---

## ⚙️ How It Works

The theme uses Plymouth's **script module** — a built-in Lua-like scripting engine that runs during early boot (before X.org/Wayland).

**Rendering pipeline:**
1. `SetUpdateFunction` fires ~30×/second, updating sprite positions and opacities
2. Each visual element is a `Sprite` with a pre-drawn `Image`
3. `SetBootProgressFunction` receives the boot progress (0.0→1.0) from systemd
4. All compositing is done in software by Plymouth's framebuffer renderer

**Performance:** The procedural script avoids loading large PNG sequences at boot time, keeping RAM usage minimal (~2–5 MB). The Python frame generator is only needed if you want pre-rendered richer imagery.

---

## 📜 License

MIT License — feel free to fork, modify, and share.

---

## 🙏 Credits

- Visual concept inspired by *Interstellar* (2014) and anime space aesthetics
- Built with [Plymouth Script Module](https://www.freedesktop.org/wiki/Software/Plymouth/)
- Frame generator uses [Pillow](https://python-pillow.org/) and [NumPy](https://numpy.org/)
