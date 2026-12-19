NEON VOICE PRO — Windows 10/11

WHAT THIS IS
A desktop real-time audio effects app. This package contains source code and a Windows build script.
It is NOT a precompiled EXE; build it on the Windows computer where it will run.

BUILD
1. Install 64-bit Python 3.11 or 3.12 from python.org.
2. During installation, enable "Add Python to PATH".
3. Extract this folder to a normal writable folder (not inside the ZIP).
4. Double-click BUILD_EXE.bat and wait for it to finish.
5. The app will be at dist\NeonVoicePro.exe.

VIRTUAL MICROPHONE
To send processed sound into Discord or a game:
1. Install VB-CABLE from the official VB-Audio website: https://vb-audio.com/Cable/
2. Restart Windows if the installer asks.
3. In this app select your physical mic as INPUT.
4. Select "CABLE Input" as OUTPUT.
5. In Discord/game select "CABLE Output" as its microphone.
Use headphones to prevent feedback.

TROUBLESHOOTING
- If the build fails, check Python is 64-bit and run BUILD_EXE.bat again.
- If audio will not start, close other apps using the microphone, rescan devices, or try a different output device.
- In Windows Settings > Privacy & security > Microphone, allow desktop apps to access the microphone.
- For best latency, use a wired headset and avoid Bluetooth audio.
- Windows audio devices sometimes need matching sample rates (48 kHz is a common choice).

LIMITATIONS / HONEST EXPECTATIONS
- The included pitch control is a lightweight resampling effect. It changes pitch but can also alter timing/formants and may sound less natural than a studio-grade voice conversion model.
- The robot, saturation, brightness, and noise gate are real-time effects.
- Presets are original character-inspired sound styles, not exact reproductions of real people, voice actors, or copyrighted characters.
- Performance, latency and sound quality depend on your microphone, audio drivers, CPU and device configuration. No software can be guaranteed "perfect" on every PC.
- This version does not contain a trained AI voice-cloning model or claim to reproduce Rick Sanchez's exact voice.
