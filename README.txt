ISHAN VOICE STUDIO
==================

Windows real-time microphone effects application.

FEATURES
- Select microphone input and audio output
- Clean, Deep, Bright, Robot and Echo effects
- Output volume control
- WAV recording
- Dark purple neon interface

BUILD ON WINDOWS
1. Install Python 3.11 (only needed to build from source).
2. Extract this project folder.
3. Double-click build_windows.bat.
4. When it finishes, find dist\ISHAN_VOICE_STUDIO.exe.

BUILD WITHOUT INSTALLING PYTHON ON YOUR PC
Upload all project files and folders to your GitHub repository, including .github/workflows/build-windows.yml.
Open the repository's Actions tab and wait for Build Windows EXE to finish.
Open the completed workflow run and download the artifact named ISHAN-VOICE-STUDIO-Windows.

AUTOMATIC RELEASE
After uploading the project, create and push a tag named v1.0.0 (or publish a GitHub release using that tag). The workflow builds the EXE on Windows and attaches it to the release.

DISCORD / GAMES
For routing audio to other apps, install VB-CABLE from the official VB-Audio website. Set this app's output to CABLE Input, then set the microphone in Discord/game to CABLE Output. Use headphones to reduce feedback.

NOTES
- The EXE is built by GitHub Actions on a Windows runner; this source ZIP does not contain a prebuilt EXE.
- Effects are lightweight audio filters, not AI voice cloning or realistic gender conversion.
- Windows may show a SmartScreen warning for a new unsigned app. Only run builds you trust.
