#!/usr/bin/env bash
# ================================================================
#  install.sh — Black Hole Plymouth Theme Installer for Fedora
# ================================================================
#  Usage:
#    sudo ./install.sh          — install the theme
#    sudo ./install.sh --remove — remove the theme
#    sudo ./install.sh --list   — list installed Plymouth themes
# ================================================================

set -euo pipefail

THEME_NAME="blackhole"
THEME_DIR="/usr/share/plymouth/themes/${THEME_NAME}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

RED='\033[0;31m'
GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
NC='\033[0m'

info()    { echo -e "${CYAN}[INFO]${NC}  $*"; }
success() { echo -e "${GREEN}[OK]${NC}    $*"; }
warn()    { echo -e "${YELLOW}[WARN]${NC}  $*"; }
error()   { echo -e "${RED}[ERROR]${NC} $*"; exit 1; }

# ── Root check ────────────────────────────────────────────────
check_root() {
    [[ $EUID -eq 0 ]] || error "Run this script as root: sudo $0"
}

# ── Dependency check ──────────────────────────────────────────
check_deps() {
    info "Checking dependencies …"
    local missing=()
    command -v plymouth          &>/dev/null || missing+=("plymouth")
    command -v plymouth-set-default-theme &>/dev/null || missing+=("plymouth-utils")
    command -v dracut            &>/dev/null || missing+=("dracut")

    if [[ ${#missing[@]} -gt 0 ]]; then
        warn "Missing packages: ${missing[*]}"
        info "Installing …"
        dnf install -y "${missing[@]}" || error "Failed to install dependencies."
    fi
    success "All dependencies satisfied."
}

# ── Install ───────────────────────────────────────────────────
install_theme() {
    check_root
    check_deps

    info "Installing Black Hole Plymouth theme to ${THEME_DIR} …"

    # Create theme directory
    install -d "${THEME_DIR}"
    install -d "${THEME_DIR}/images"

    # Copy core theme files
    install -m 644 "${SCRIPT_DIR}/blackhole.plymouth" "${THEME_DIR}/"
    install -m 644 "${SCRIPT_DIR}/blackhole.script"   "${THEME_DIR}/"

    # Copy frames if they exist
    if [[ -d "${SCRIPT_DIR}/frames" ]]; then
        info "Copying animation frames …"
        cp -r "${SCRIPT_DIR}/frames/"* "${THEME_DIR}/images/" 2>/dev/null || true
        success "Frames copied."
    else
        warn "No frames/ directory found. Procedural Plymouth script will be used."
        warn "Run: python3 generate_frames.py --output frames/ to generate them."
    fi

    # Copy static images if any
    if [[ -d "${SCRIPT_DIR}/images" ]]; then
        cp -r "${SCRIPT_DIR}/images/"* "${THEME_DIR}/images/" 2>/dev/null || true
    fi

    success "Theme files installed."

    # Set as default Plymouth theme
    info "Setting '${THEME_NAME}' as default Plymouth theme …"
    plymouth-set-default-theme -R "${THEME_NAME}" \
        || error "Failed to set Plymouth theme. Check plymouth-set-default-theme."

    success "Theme set to '${THEME_NAME}'."

    # Rebuild initramfs with Dracut (Fedora standard)
    info "Rebuilding initramfs (this may take a minute) …"
    dracut --force \
        || error "dracut failed. Try manually: sudo dracut --force"

    success "Initramfs rebuilt."
    echo
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${GREEN}  ✓ Black Hole Plymouth theme installed successfully!${NC}"
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo
    info "To preview:   sudo plymouthd --no-daemon --debug && sudo plymouth --show-splash && sleep 5 && sudo plymouth quit"
    info "To reboot:    sudo reboot"
}

# ── Uninstall ─────────────────────────────────────────────────
remove_theme() {
    check_root

    info "Removing Black Hole Plymouth theme …"

    # Switch back to default theme first
    local current
    current=$(plymouth-set-default-theme 2>/dev/null || echo "bgrt")
    if [[ "${current}" == "${THEME_NAME}" ]]; then
        info "Reverting to default theme (bgrt) …"
        plymouth-set-default-theme -R bgrt \
            || warn "Could not revert to bgrt. Set manually with: plymouth-set-default-theme <name>"
    fi

    # Remove theme directory
    if [[ -d "${THEME_DIR}" ]]; then
        rm -rf "${THEME_DIR}"
        success "Theme directory removed: ${THEME_DIR}"
    else
        warn "Theme directory not found (already removed?)."
    fi

    # Rebuild initramfs
    info "Rebuilding initramfs …"
    dracut --force || warn "dracut failed. Run manually: sudo dracut --force"

    success "Black Hole theme removed."
}

# ── List themes ───────────────────────────────────────────────
list_themes() {
    info "Installed Plymouth themes:"
    ls /usr/share/plymouth/themes/ | while read -r theme; do
        current=$(plymouth-set-default-theme 2>/dev/null || echo "")
        if [[ "${theme}" == "${current}" ]]; then
            echo -e "  ${GREEN}▶ ${theme} (active)${NC}"
        else
            echo    "    ${theme}"
        fi
    done
}

# ── Argument dispatch ─────────────────────────────────────────
case "${1:-}" in
    --remove|-r)  remove_theme ;;
    --list|-l)    list_themes  ;;
    --help|-h)
        echo "Usage: sudo $0 [--remove | --list | --help]"
        echo "  (no args)    Install the Black Hole Plymouth theme"
        echo "  --remove     Remove the theme and restore defaults"
        echo "  --list       List all installed Plymouth themes"
        ;;
    *)            install_theme ;;
esac
