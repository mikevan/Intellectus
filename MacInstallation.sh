#!/usr/bin/env bash

set -Eeuo pipefail

REPO_URL="https://github.com/mikevan/Intellectus.git"
REPO="${INTELLECTUS_HOME:-$HOME/Intellectus}"
TOOLS="$HOME/.local/opt"
STATE="$HOME/.local/share/intellectus"
KARAF_VERSION="4.4.13"
COLIBRI_VERSION="2.1.0"
MODEL_REPO="Kreuzzelg/qwen36-35b-a3b-colibri-i4-gs64"

CORE_ONLY=false

if [[ "${1:-}" == "--core-only" ]]; then
    CORE_ONLY=true
fi

info() { printf '\033[1;32m[INFO]\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[WARN]\033[0m %s\n' "$*"; }
fail() { printf '\033[1;31m[FAIL]\033[0m %s\n' "$*" >&2; exit 1; }

has() {
    command -v "$1" >/dev/null 2>&1
}

trap 'fail "Bootstrap failed at line $LINENO."' ERR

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
        RAM_BYTES="$(sysctl -n hw.memsize)"
        ;;
    Linux)
        cat /etc/os-release
        RAM_BYTES="$(awk '/MemTotal:/ {printf "%.0f", $2*1024}' /proc/meminfo)"
        ;;
    *)
        fail "Unsupported operating system: $OS"
        ;;
esac

RAM_GIB=$((RAM_BYTES / 1024 / 1024 / 1024))
info "Physical RAM: approximately ${RAM_GIB} GiB"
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

    if ! has brew; then
        if [[ -x /usr/local/bin/brew ]]; then
            eval "$(/usr/local/bin/brew shellenv)"
        elif [[ -x /opt/homebrew/bin/brew ]]; then
            eval "$(/opt/homebrew/bin/brew shellenv)"
        fi
    fi

    if ! has brew; then
        info "Installing Homebrew."

        /bin/bash -c "$(curl -fsSL \
          https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

        if [[ "$ARCH" == "arm64" ]]; then
            eval "$(/opt/homebrew/bin/brew shellenv)"
        else
            eval "$(/usr/local/bin/brew shellenv)"
        fi
    fi

    for package in git python@3.14 node@22 openjdk@17; do
        if ! brew list --versions "$package" >/dev/null 2>&1; then
            brew install "$package"
        fi
    done

    export PATH="$(brew --prefix node@22)/bin:$PATH"
    export PATH="$(brew --prefix python@3.14)/bin:$PATH"
    export JAVA_HOME="$(brew --prefix openjdk@17)/libexec/openjdk.jdk/Contents/Home"
    export PATH="$JAVA_HOME/bin:$PATH"

    PYTHON="$(brew --prefix python@3.14)/bin/python3.14"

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

java -version 2>&1 | grep -q '"17\.' ||
    fail "Java 17 is required."

# ---------------------------------------------------------
# 4. Obtain Intellectus
# ---------------------------------------------------------

if [[ ! -d "$REPO/.git" ]]; then
    info "Cloning Intellectus into $REPO."

    git clone --branch main "$REPO_URL" "$REPO"
else
    info "Existing Intellectus checkout detected."
fi

cd "$REPO"

info "Repository revision:"
git rev-parse HEAD

# ---------------------------------------------------------
# 5. Create isolated Python environment
# ---------------------------------------------------------

LOCAL="$REPO/.intellectus-local"

mkdir -p "$LOCAL"

if [[ ! -x "$LOCAL/python/bin/python" ]]; then
    "$PYTHON" -m venv "$LOCAL/python"
fi

source "$LOCAL/python/bin/activate"

python -m pip install --upgrade pip
python -m pip install pathspec==0.12.1 huggingface_hub

export INTELLECTUS_PYTHON="$LOCAL/python/bin/python"
export INTELLECTUS_UNDERSTANDING="$REPO/Understanding"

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

node IntellectusRuntime/roundtrip/roundtrip.mjs "$REPO"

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

    if (( RAM_GIB < 30 )); then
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

    python "$COLIBRI_HOME/c/coli" info

    COLIBRI_MODEL_DIR="$STATE/models/qwen36-35b"

    mkdir -p "$COLIBRI_MODEL_DIR"

    info "Downloading or resuming the Qwen checkpoint."

    hf download "$MODEL_REPO" \
        --local-dir "$COLIBRI_MODEL_DIR"

    export COLIBRI_HOME
    export COLIBRI_MODEL_DIR

    info "Running Colibri diagnostics."

    python "$COLIBRI_HOME/c/coli" doctor \
        --model "$COLIBRI_MODEL_DIR"

    # Save reusable environment configuration.

    {
        printf 'export COLIBRI_HOME=%q\n' "$COLIBRI_HOME"
        printf 'export COLIBRI_MODEL_DIR=%q\n' "$COLIBRI_MODEL_DIR"
        printf 'export COLI_ENGINE=%q\n' "$COLIBRI_HOME/c/qwen36"
        printf 'export INTELLECTUS_PYTHON=%q\n' "$INTELLECTUS_PYTHON"
        printf 'export INTELLECTUS_UNDERSTANDING=%q\n' "$INTELLECTUS_UNDERSTANDING"
        printf 'export KARAF_HOME=%q\n' "$KARAF_HOME"
        printf 'export JAVA_HOME=%q\n' "$JAVA_HOME"
        printf 'export PATH=%q:$PATH\n' "$(dirname "$(command -v node)")"
    } > "$LOCAL/environment.sh"

fi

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
    echo "Environment: $LOCAL/environment.sh"
fi

echo
echo "Live inference and full historical Karaf lifecycle qualification"
echo "remain separate verification steps."