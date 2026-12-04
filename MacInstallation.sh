#!/usr/bin/env bash

set -Eeuo pipefail

REPO_URL="https://github.com/mikevan/Intellectus.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
if [[ -e "$SCRIPT_DIR/.git" && -f "$SCRIPT_DIR/Understanding/package.json" ]]; then
    DEFAULT_REPO="$SCRIPT_DIR"
else
    DEFAULT_REPO="$HOME/Intellectus"
fi
REPO="${INTELLECTUS_HOME:-$DEFAULT_REPO}"
TOOLS="$HOME/.local/opt"
STATE="$HOME/.local/share/intellectus"
KARAF_VERSION="4.4.13"
COLIBRI_VERSION="2.1.0"
MODEL_REPO="Kreuzzelg/qwen36-35b-a3b-colibri-i4-gs64"

CORE_ONLY=false

for arg in "$@"; do
    case "$arg" in
        --core-only) CORE_ONLY=true ;;
        -h|--help)
            printf 'Usage: bash %s [--core-only]\n' "${0##*/}"
            printf 'Install and verify Intellectus; --core-only skips Colibri and the model.\n'
            exit 0 ;;
        *) printf 'Unknown option: %s\n' "$arg" >&2; exit 2 ;;
    esac
done

info() { printf '\033[1;32m[INFO]\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[WARN]\033[0m %s\n' "$*"; }
fail() { printf '\033[1;31m[FAIL]\033[0m %s\n' "$*" >&2; exit 1; }

has() {
    command -v "$1" >/dev/null 2>&1
}

trap 'fail "Bootstrap failed at line $LINENO (exit $?): $BASH_COMMAND"' ERR

OS="$(uname -s)"
ARCH="$(uname -m)"

mkdir -p "$TOOLS" "$STATE" "$HOME/.local/bin"

export PATH="$HOME/.local/bin:$PATH"

# ---------------------------------------------------------
# 1. Inspect operating environment
# ---------------------------------------------------------

info "Operating system: $OS"
info "CPU architecture: $ARCH"

case "$OS" in
    Darwin)
        sw_vers
        sysctl -n machdep.cpu.brand_string 2>/dev/null || true
        RAM_BYTES="$(sysctl -n hw.memsize 2>/dev/null || true)"
        ;;
    Linux)
        cat /etc/os-release
        RAM_BYTES="$(awk '/MemTotal:/ {printf "%.0f", $2*1024}' /proc/meminfo)"
        ;;
    *)
        fail "Unsupported operating system: $OS"
        ;;
esac

if [[ "$RAM_BYTES" =~ ^[0-9]+$ ]]; then
    RAM_GIB=$((RAM_BYTES / 1024 / 1024 / 1024))
    info "Physical RAM: approximately ${RAM_GIB} GiB"
else
    RAM_GIB=0
    warn "Unable to determine physical RAM."
fi
df -h "$HOME"

# ---------------------------------------------------------
# 2. Install operating-system prerequisites
# ---------------------------------------------------------

if [[ "$OS" == "Darwin" ]]; then

    if ! xcode-select -p >/dev/null 2>&1 ||
       ! xcrun --find clang >/dev/null 2>&1; then

        info "Installing Apple command-line developer tools."
        xcode-select --install || true

        echo "Complete the Apple installer, then rerun this script."
        exit 1
    fi

    if [[ "$ARCH" == "x86_64" ]]; then
        # Homebrew no longer provisions this Intel Mac. Use upstream
        # distributions that support x86_64 macOS instead.
        info "Installing Intel Mac prerequisites without Homebrew."

        if ! has python3.14; then
            if ! has uv; then
                curl -fsSL https://astral.sh/uv/install.sh -o "$STATE/install-uv.sh"
                UV_INSTALL_DIR="$HOME/.local/bin" UV_NO_MODIFY_PATH=1 sh "$STATE/install-uv.sh"
                hash -r
            fi
            uv python install 3.14
            PYTHON="$(uv python find 3.14)"
        else
            PYTHON="$(command -v python3.14)"
        fi

        NODE_VERSION="22.23.2"
        NODE_DIST="node-v$NODE_VERSION-darwin-x64"
        NODE_HOME="$TOOLS/$NODE_DIST"
        if [[ ! -x "$NODE_HOME/bin/node" || ! -x "$NODE_HOME/bin/npm" ]]; then
            info "Installing Node.js $NODE_VERSION for Intel macOS."
            NODE_BASE="https://nodejs.org/dist/v$NODE_VERSION"
            curl -fsSL "$NODE_BASE/SHASUMS256.txt" -o "$STATE/node-shasums.txt"
            curl -fsSL "$NODE_BASE/$NODE_DIST.tar.gz" -o "$STATE/$NODE_DIST.tar.gz"
            (
                cd "$STATE"
                awk -v file="$NODE_DIST.tar.gz" '$2 == file {print; found=1} END {if (!found) exit 1}' node-shasums.txt |
                    shasum -a 256 -c -
            )
            tar -xzf "$STATE/$NODE_DIST.tar.gz" -C "$TOOLS"
        fi
        export PATH="$NODE_HOME/bin:$PATH"

        JAVA_HOME="$(/usr/libexec/java_home -v 17 2>/dev/null || true)"
        if [[ -z "$JAVA_HOME" || ! -x "$JAVA_HOME/bin/javac" ]] ||
           ! "$JAVA_HOME/bin/java" -version 2>&1 | grep '"17\.' >/dev/null; then
            JAVA_HOME="$TOOLS/temurin-17-intel/Contents/Home"
            if [[ ! -x "$JAVA_HOME/bin/javac" ]]; then
                info "Installing Eclipse Temurin JDK 17 for Intel macOS."
                JAVA_API="https://api.adoptium.net/v3/binary/latest/17/ga/mac/x64/jdk/hotspot/normal/eclipse"
                JAVA_LINK="$(curl -fsS -o /dev/null -w '%{redirect_url}' "$JAVA_API")"
                [[ "$JAVA_LINK" == https://* ]] || fail "No Intel macOS JDK download returned by Adoptium."
                curl -fsSL "$JAVA_LINK.sha256.txt" -o "$STATE/temurin-17-intel.sha256"
                JAVA_SHA="$(awk 'NR == 1 {print $1}' "$STATE/temurin-17-intel.sha256")"
                curl -fsSL "$JAVA_LINK" -o "$STATE/temurin-17-intel.tar.gz"
                (
                    cd "$STATE"
                    printf '%s  %s\n' "$JAVA_SHA" temurin-17-intel.tar.gz | shasum -a 256 -c -
                )
                mkdir -p "$TOOLS/temurin-17-intel"
                tar -xzf "$STATE/temurin-17-intel.tar.gz" --strip-components 1 -C "$TOOLS/temurin-17-intel"
            fi
        fi
        export JAVA_HOME
        export PATH="$JAVA_HOME/bin:$PATH"
    elif [[ "$ARCH" == "arm64" ]]; then
        if ! has brew; then
            if [[ -x /opt/homebrew/bin/brew ]]; then
                eval "$(/opt/homebrew/bin/brew shellenv)"
            fi
        fi

        if ! has brew; then
            info "Installing Homebrew."

            curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh \
                -o "$STATE/install-homebrew.sh"
            /bin/bash "$STATE/install-homebrew.sh"

            eval "$(/opt/homebrew/bin/brew shellenv)"
        fi

        for package in git python@3.14 node@22 openjdk@17; do
            if [[ -z "$(brew list --versions "$package" 2>/dev/null)" ]]; then
                brew install "$package"
            fi
        done

        export PATH="$(brew --prefix node@22)/bin:$PATH"
        export PATH="$(brew --prefix python@3.14)/libexec/bin:$(brew --prefix python@3.14)/bin:$PATH"
        export JAVA_HOME="$(brew --prefix openjdk@17)/libexec/openjdk.jdk/Contents/Home"
        export PATH="$JAVA_HOME/bin:$PATH"

        PYTHON="$(brew --prefix python@3.14)/bin/python3.14"
    else
        fail "Unsupported macOS architecture: $ARCH"
    fi

else

    has apt-get || fail "Automatic Linux provisioning currently requires Debian or Ubuntu."

    if [[ "$(id -u)" == "0" ]]; then
        SUDO=()
    else
        SUDO=(sudo)
    fi

    info "Installing missing Linux prerequisites."

    "${SUDO[@]}" apt-get update
    "${SUDO[@]}" apt-get install -y \
        git curl ca-certificates \
        build-essential pkg-config \
        python3 python3-venv \
        openjdk-17-jdk \
        tar gzip unzip

    # Install Python 3.14 independently of system Python.

    if has python3.14; then
        PYTHON="$(command -v python3.14)"
    else
        if ! has uv; then
            curl -fsSL https://astral.sh/uv/install.sh \
                -o "$STATE/install-uv.sh"
            sh "$STATE/install-uv.sh"
        fi

        export PATH="$HOME/.local/bin:$PATH"

        uv python install 3.14
        PYTHON="$(uv python find 3.14)"
    fi

    case "$ARCH" in
        x86_64) NODE_ARCH="x64";;
        aarch64|arm64) NODE_ARCH="arm64";;
        *) fail "Unsupported Linux architecture: $ARCH";;
    esac

    # Install the current Node 22 distribution if required.

    if ! has node ||
       ! node --version | grep -q '^v22\.' ||
       ! has npm; then

        info "Installing Node.js 22."

        NODE_BASE="https://nodejs.org/dist/latest-v22.x"

        curl -fsSL "$NODE_BASE/SHASUMS256.txt" \
            -o "$STATE/node-shasums.txt"

        NODE_FILE="$(awk -v arch="$NODE_ARCH" \
            '$2 ~ ("linux-" arch "\\.tar\\.xz$") {print $2; exit}' \
            "$STATE/node-shasums.txt")"

        [[ -n "$NODE_FILE" ]] || fail "Node distribution not found."

        curl -fsSL "$NODE_BASE/$NODE_FILE" \
            -o "$STATE/$NODE_FILE"

        (
            cd "$STATE"
            grep " $NODE_FILE$" node-shasums.txt | sha256sum -c -
        )

        tar -xf "$STATE/$NODE_FILE" -C "$TOOLS"

        export PATH="$TOOLS/${NODE_FILE%.tar.xz}/bin:$PATH"
    fi

    JAVA_HOME="$(dirname "$(dirname "$(readlink -f "$(command -v javac)")")")"
    export JAVA_HOME
    export PATH="$JAVA_HOME/bin:$PATH"

fi

# ---------------------------------------------------------
# 3. Verify essential dependencies
# ---------------------------------------------------------

info "Verifying development tools."

git --version
"$PYTHON" --version
node --version
npm --version
java -version
javac -version
jar --version

node -e '
const [major, minor] = process.versions.node.split(".").map(Number);
if (major !== 22 || minor < 15) process.exit(1);
' || fail "Node.js 22.15 or newer in the 22.x series is required."

node --experimental-strip-types \
    -e 'console.log("TypeScript stripping available")'

"$PYTHON" -c '
import sys
assert sys.version_info[:2] >= (3, 14)
'

JAVA_VERSION="$(java -version 2>&1)"
printf '%s\n' "$JAVA_VERSION" | grep '"17\.' >/dev/null ||
    fail "Java 17 is required."

# ---------------------------------------------------------
# 4. Obtain Intellectus
# ---------------------------------------------------------

if [[ ! -e "$REPO/.git" ]]; then
    info "Cloning Intellectus into $REPO."

    git clone --branch main "$REPO_URL" "$REPO"
else
    info "Existing Intellectus checkout detected."
fi

cd "$REPO"
REPO="$(pwd -P)"

info "Repository revision:"
git rev-parse HEAD

# ---------------------------------------------------------
# 5. Create isolated Python environment
# ---------------------------------------------------------

LOCAL="$REPO/.intellectus-local"

mkdir -p "$LOCAL"

if [[ ! -x "$LOCAL/python/bin/python" ]] ||
   ! "$LOCAL/python/bin/python" -c 'import sys; assert sys.version_info[:2] == (3, 14)' 2>/dev/null; then
    if [[ -f "$LOCAL/python/pyvenv.cfg" ]]; then
        "$PYTHON" -m venv --upgrade "$LOCAL/python"
    else
        "$PYTHON" -m venv "$LOCAL/python"
    fi
fi

source "$LOCAL/python/bin/activate"

python -m pip install --upgrade pip
python -m pip install pathspec==0.12.1
if [[ "$CORE_ONLY" == false ]]; then
    python -m pip install huggingface_hub
fi

export INTELLECTUS_PYTHON="$LOCAL/python/bin/python"
export INTELLECTUS_UNDERSTANDING="$REPO/Understanding"
export INTELLECTUS_MONOREPO="$REPO"
export INTELLECTUS_COMPLEXITY="$REPO/complexity"
export PYTHONUTF8=1
export PYTHONDONTWRITEBYTECODE=1
export npm_config_cache="$LOCAL/npm-cache"
export npm_config_python="$INTELLECTUS_PYTHON"

# ---------------------------------------------------------
# 6. Install locked Node dependencies
# ---------------------------------------------------------

for component in \
    Understanding \
    complexity \
    Witness \
    DeepTest \
    UntangleIt \
    MADTPackage
do
    if [[ -f "$REPO/$component/package-lock.json" ]]; then
        info "Installing $component dependencies."
        npm --prefix "$REPO/$component" ci
    else
        fail "Missing dependency lockfile: $component"
    fi
done

# ---------------------------------------------------------
# 7. Build and test core libraries
# ---------------------------------------------------------

for component in Understanding complexity; do
    info "Building $component."
    npm --prefix "$REPO/$component" run build

    info "Testing $component."
    npm --prefix "$REPO/$component" test
done

# ---------------------------------------------------------
# 8. Install Apache Karaf
# ---------------------------------------------------------

KARAF_HOME="$TOOLS/apache-karaf-$KARAF_VERSION"

if [[ ! -x "$KARAF_HOME/bin/karaf" ]]; then

    info "Installing Apache Karaf $KARAF_VERSION."

    ARCHIVE="apache-karaf-$KARAF_VERSION.tar.gz"
    BASE="https://archive.apache.org/dist/karaf/$KARAF_VERSION"

    curl -fsSL "$BASE/$ARCHIVE" -o "$STATE/$ARCHIVE"
    curl -fsSL "$BASE/$ARCHIVE.sha512" \
        -o "$STATE/$ARCHIVE.sha512"

    python - "$STATE/$ARCHIVE" <<'PY'
import hashlib
import pathlib
import re
import sys

archive = pathlib.Path(sys.argv[1])
checksum = pathlib.Path(str(archive) + ".sha512").read_text()
match = re.search(r"\b[0-9a-fA-F]{128}\b", checksum)
assert match, "Invalid checksum file"

with archive.open("rb") as stream:
    actual = hashlib.file_digest(stream, "sha512").hexdigest()

assert actual == match.group(0).lower(), "Karaf checksum mismatch"
print("Karaf checksum verified")
PY

    tar -xzf "$STATE/$ARCHIVE" -C "$TOOLS"

fi

export KARAF_HOME

info "Karaf installed: $KARAF_HOME"

# ---------------------------------------------------------
# 9. Run deterministic research qualification
# ---------------------------------------------------------

info "Running Controlled Inventory qualification."

python -B \
    site/ArchitectureRepository/research/Controlled-Inventory/Control/qualify.py

info "Running P3 qualification."

python -B \
    site/ArchitectureRepository/research/P3/preflight.py

info "Running P4 qualification."

python -B \
    site/ArchitectureRepository/research/P4/preflight.py

info "Testing the Intellectus runtime bridge."

node --test IntellectusRuntime/test/bridge.test.mjs

info "Testing round-trip reconstruction."

REPORT="$(mktemp -d "$LOCAL/qualification-XXXXXXXX")"
node IntellectusRuntime/roundtrip/roundtrip.mjs "$REPO" "$REPORT/roundtrip"

# ---------------------------------------------------------
# 10. Build and validate documentation
# ---------------------------------------------------------

info "Building the Intellectus website."

python -X utf8 -B site/scripts/build-site.py

if [[ -f site/scripts/check-links.py ]]; then
    python -B site/scripts/check-links.py site/public
else
    fail "Website link checker is missing."
fi

# ---------------------------------------------------------
# 11. Install Colibri and Qwen model
# ---------------------------------------------------------

if [[ "$CORE_ONLY" == false ]]; then

    FREE_KIB="$(df -Pk "$STATE" | awk 'END {print $4}')"
    FREE_GIB=$((FREE_KIB / 1024 / 1024))

    if (( FREE_GIB < 30 )); then
        fail "At least 30 GiB free disk space is required for Colibri and its checkpoint."
    fi

    if (( RAM_GIB > 0 && RAM_GIB < 30 )); then
        warn "This machine has ${RAM_GIB} GiB RAM."
        warn "The reference Qwen checkpoint may perform poorly or fail to load."
        warn "The model will be installed but inference will not start automatically."
    fi

    COLIBRI_HOME="$TOOLS/colibri-src-v$COLIBRI_VERSION"

    if [[ ! -d "$COLIBRI_HOME/.git" ]]; then
        info "Downloading Colibri $COLIBRI_VERSION."

        git clone \
            --branch "v$COLIBRI_VERSION" \
            --depth 1 \
            https://github.com/JustVugg/colibri.git \
            "$COLIBRI_HOME"
    fi

    info "Building the Colibri CPU inference engine."

    make -C "$COLIBRI_HOME/c" qwen36

    [[ -x "$COLIBRI_HOME/c/qwen36" ]] ||
        fail "Colibri engine build did not produce an executable."

    COLIBRI_MODEL_DIR="$STATE/models/qwen36-35b"

    mkdir -p "$COLIBRI_MODEL_DIR"

    info "Downloading or resuming the Qwen checkpoint."

    "$LOCAL/python/bin/hf" download "$MODEL_REPO" \
        --local-dir "$COLIBRI_MODEL_DIR"

    export COLIBRI_HOME
    export COLIBRI_MODEL_DIR

    info "Inspecting the downloaded Colibri model."
    python "$COLIBRI_HOME/c/coli" info --model "$COLIBRI_MODEL_DIR"

    info "Running Colibri diagnostics."

    python "$COLIBRI_HOME/c/coli" doctor \
        --model "$COLIBRI_MODEL_DIR"

fi

# Save reusable environment configuration for both installation modes.
{
    if [[ "$CORE_ONLY" == false ]]; then
        printf 'export COLIBRI_HOME=%q\n' "$COLIBRI_HOME"
        printf 'export COLIBRI_MODEL_DIR=%q\n' "$COLIBRI_MODEL_DIR"
        printf 'export COLI_ENGINE=%q\n' "$COLIBRI_HOME/c/qwen36"
    fi
    printf 'export INTELLECTUS_PYTHON=%q\n' "$INTELLECTUS_PYTHON"
    printf 'export INTELLECTUS_UNDERSTANDING=%q\n' "$INTELLECTUS_UNDERSTANDING"
    printf 'export INTELLECTUS_MONOREPO=%q\n' "$INTELLECTUS_MONOREPO"
    printf 'export INTELLECTUS_COMPLEXITY=%q\n' "$INTELLECTUS_COMPLEXITY"
    printf 'export KARAF_HOME=%q\n' "$KARAF_HOME"
    printf 'export JAVA_HOME=%q\n' "$JAVA_HOME"
    printf 'export PATH=%q:%q:%q:$PATH\n' "$LOCAL/python/bin" "$(dirname "$(command -v node)")" "$JAVA_HOME/bin"
} > "$LOCAL/environment.sh"

# ---------------------------------------------------------
# 12. Completion report
# ---------------------------------------------------------

echo
info "Intellectus bootstrap and deterministic verification completed."

echo "Repository: $REPO"
echo "Revision:   $(git rev-parse HEAD)"
echo "Website:    $REPO/site/public/index.html"
echo "Python:     $(python --version)"
echo "Node:       $(node --version)"
echo "Karaf:      $KARAF_HOME"

if [[ "$CORE_ONLY" == false ]]; then
    echo "Colibri:    $COLIBRI_HOME"
    echo "Model:      $COLIBRI_MODEL_DIR"
fi
echo "Environment: $LOCAL/environment.sh"
echo "Reports:     $REPORT"

echo
echo "Live inference and full historical Karaf lifecycle qualification"
echo "remain separate verification steps."
