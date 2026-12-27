# Bash Speaker

A lightweight dark-mode text-to-speech desktop app for Linux and Chromebook (Crostini) featuring neural voices (Amy, Lessac, Ryan, Joe), classic eSpeak voices, speed/pitch controls, and `.WAV` export.

## How to Install
1. Download and extract this folder.
2. Open a terminal inside the folder and run:
   ```bash
   chmod +x install.sh
   ./install.sh


cat << 'EOF' > ~/bash-speaker-release/install.sh
#!/bin/bash
set -e

echo "=== Installing Bash Speaker ==="

# 1. Install system dependencies
sudo apt update
sudo apt install -y python3 python3-tk python3-pip espeak-ng alsa-utils

# 2. Install Piper TTS
pip3 install --break-system-packages piper-tts pathvalidate 2>/dev/null || pip3 install piper-tts pathvalidate

# 3. Download neural voices
echo "Downloading neural voices (Amy, Lessac, Ryan, Joe)..."
mkdir -p ~/.local/share/piper-voices
cd ~/.local/share/piper-voices
python3 -m piper.download_voices en_US-amy-medium en_US-lessac-medium en_US-ryan-medium en_US-joe-medium
cd - > /dev/null

# 4. Install the main application
sudo cp "$(dirname "$0")/bash-speaker.py" /usr/local/bin/bash-speaker
sudo chmod +x /usr/local/bin/bash-speaker

# 5. Install icon & desktop launcher entry
mkdir -p ~/.local/share/icons/hicolor/256x256/apps
if [ -f "$(dirname "$0")/bash-speaker.png" ]; then
    cp "$(dirname "$0")/bash-speaker.png" ~/.local/share/icons/hicolor/256x256/apps/bash-speaker.png
    gtk-update-icon-cache -f -t ~/.local/share/icons/hicolor 2>/dev/null || true
fi

mkdir -p ~/.local/share/applications
cat << 'DESKTOP' > ~/.local/share/applications/speaker.desktop
[Desktop Entry]
Name=Bash Speaker
Comment=Speak text out loud with neural and classic voices
Exec=/usr/local/bin/bash-speaker
Icon=bash-speaker
Terminal=false
Type=Application
Categories=Utility;Audio;
StartupNotify=false
DESKTOP

update-desktop-database ~/.local/share/applications 2>/dev/null || true

echo "=== Installation Complete! ==="
echo "Open 'Bash Speaker' from your App Launcher or run 'bash-speaker' in Terminal."
