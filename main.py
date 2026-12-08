import sys, time
import numpy as np
import sounddevice as sd
import soundfile as sf
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QSlider, QMessageBox, QFrame)

APP_NAME = 'ISHAN VOICE STUDIO'

class VoiceStudio(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(760, 520)
        self.stream = None
        self.recording = False
        self.recorded = []
        self.effect = 'Clean'
        self.gain = 1.0
        self._build_ui()
        self.refresh_devices()

    def _build_ui(self):
        self.setStyleSheet('''
            QMainWindow, QWidget { background:#101322; color:#eef0ff; font-family:Segoe UI; }
            QLabel#title { color:#bda7ff; font-size:27px; font-weight:800; }
            QLabel#sub { color:#9ba3c7; font-size:12px; }
            QFrame#panel { background:#1a2036; border:1px solid #343b60; border-radius:16px; }
            QComboBox { background:#252d49; border:1px solid #505a87; border-radius:8px; padding:9px; min-width:220px; }
            QPushButton { background:#7655e8; border:0; border-radius:10px; padding:12px 18px; font-weight:700; }
            QPushButton:hover { background:#9278ff; }
            QPushButton#secondary { background:#303957; }
            QPushButton#danger { background:#c04469; }
            QSlider::groove:horizontal { height:7px; background:#343b60; border-radius:3px; }
            QSlider::handle:horizontal { background:#bda7ff; width:17px; margin:-5px 0; border-radius:8px; }
        ''')
        root = QWidget(); self.setCentralWidget(root); layout = QVBoxLayout(root); layout.setContentsMargins(30,25,30,25); layout.setSpacing(16)
        title = QLabel('ISHAN VOICE STUDIO'); title.setObjectName('title'); layout.addWidget(title)
        sub = QLabel('REAL-TIME VOICE EFFECTS  •  MICROPHONE STUDIO'); sub.setObjectName('sub'); layout.addWidget(sub)
        panel = QFrame(); panel.setObjectName('panel'); p = QVBoxLayout(panel); p.setContentsMargins(22,20,22,20); p.setSpacing(14)
        row = QHBoxLayout(); row.addWidget(QLabel('Microphone input')); self.input_box = QComboBox(); row.addWidget(self.input_box,1); p.addLayout(row)
        row = QHBoxLayout(); row.addWidget(QLabel('Audio output')); self.output_box = QComboBox(); row.addWidget(self.output_box,1); p.addLayout(row)
        row = QHBoxLayout(); row.addWidget(QLabel('Voice effect')); self.effect_box = QComboBox(); self.effect_box.addItems(['Clean','Deep','Bright','Robot','Echo']); self.effect_box.currentTextChanged.connect(self.set_effect); row.addWidget(self.effect_box,1); p.addLayout(row)
        row = QHBoxLayout(); row.addWidget(QLabel('Output volume')); self.volume = QSlider(Qt.Horizontal); self.volume.setRange(0,200); self.volume.setValue(100); self.volume.valueChanged.connect(lambda v: setattr(self,'gain',v/100)); row.addWidget(self.volume,1); p.addLayout(row)
        layout.addWidget(panel)
        buttons = QHBoxLayout(); self.start_btn = QPushButton('▶  START VOICE'); self.start_btn.clicked.connect(self.start_audio); buttons.addWidget(self.start_btn)
        stop = QPushButton('■  STOP'); stop.setObjectName('secondary'); stop.clicked.connect(self.stop_audio); buttons.addWidget(stop)
        rec = QPushButton('●  RECORD WAV'); rec.setObjectName('danger'); rec.clicked.connect(self.save_recording); buttons.addWidget(rec); layout.addLayout(buttons)
        self.status = QLabel('●  READY — Select your devices and press START VOICE'); self.status.setStyleSheet('color:#9fe6c1; padding:8px;'); layout.addWidget(self.status)
        note = QLabel('Tip: For Discord / games, use a virtual audio cable such as VB-CABLE. Set this app output to CABLE Input, then choose CABLE Output as your microphone in the other app.')
        note.setWordWrap(True); note.setObjectName('sub'); layout.addWidget(note)
        refresh = QPushButton('↻  REFRESH AUDIO DEVICES'); refresh.setObjectName('secondary'); refresh.clicked.connect(self.refresh_devices); layout.addWidget(refresh)

    def refresh_devices(self):
        self.input_box.clear(); self.output_box.clear()
        try:
            devices = sd.query_devices()
            for i,d in enumerate(devices):
                if d['max_input_channels'] > 0: self.input_box.addItem(f"{d['name']}  (#{i})", i)
                if d['max_output_channels'] > 0: self.output_box.addItem(f"{d['name']}  (#{i})", i)
            self.status.setText('●  AUDIO DEVICES READY')
        except Exception as e: self.status.setText('Audio device error: ' + str(e))

    def set_effect(self, name): self.effect = name

    def process(self, x):
        y = x.copy()
        if self.effect == 'Deep': y *= 0.72
        elif self.effect == 'Bright': y = np.clip(y * 1.35, -1, 1)
        elif self.effect == 'Robot': y = np.sign(y) * np.abs(y) ** 0.65
        elif self.effect == 'Echo':
            if not hasattr(self,'echo_prev'): self.echo_prev = np.zeros_like(y)
            y = y + self.echo_prev * 0.35; self.echo_prev = x.copy() * 0.55
        return np.clip(y * self.gain, -1, 1)

    def start_audio(self):
        if self.stream: return
        try:
            inp = self.input_box.currentData(); out = self.output_box.currentData()
            if inp is None or out is None: raise RuntimeError('Please select an input and output device.')
            self.recorded = []; self.recording = True
            def callback(indata, outdata, frames, timing, status):
                data = self.process(indata)
                outdata[:] = data
                if self.recording: self.recorded.append(data.copy())
            self.stream = sd.Stream(device=(inp,out), channels=1, samplerate=44100, blocksize=512, callback=callback)
            self.stream.start(); self.status.setText('●  LIVE — Voice is running'); self.status.setStyleSheet('color:#9fe6c1; padding:8px;')
        except Exception as e:
            self.stream = None; QMessageBox.critical(self,'Audio error',str(e)); self.status.setText('Could not start audio. Check device settings.')

    def stop_audio(self):
        self.recording = False
        if self.stream:
            try: self.stream.stop(); self.stream.close()
            except Exception: pass
            self.stream = None
        self.status.setText('●  STOPPED')

    def save_recording(self):
        if not self.recorded:
            QMessageBox.information(self,'No recording','Start voice first. Audio will be captured while it is running.'); return
        try:
            audio = np.concatenate(self.recorded, axis=0)
            filename = f'ISHAN_VOICE_RECORDING_{time.strftime("%Y%m%d_%H%M%S")}.wav'
            sf.write(filename, audio, 44100)
            QMessageBox.information(self,'Saved',f'Recording saved as:\n{filename}')
        except Exception as e: QMessageBox.critical(self,'Save error',str(e))

    def closeEvent(self, event): self.stop_audio(); event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setFont(QFont('Segoe UI', 10))
    window = VoiceStudio(); window.show()
    sys.exit(app.exec())
