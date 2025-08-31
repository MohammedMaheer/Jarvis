import sys
from PyQt5 import QtCore, QtGui, QtWidgets
import math
import socket
import threading
import time

class JarvisGlyphOverlay(QtWidgets.QWidget):
    def __init__(self, size=180):
        super().__init__()
        self.size = size
        self.focus_mode = False
        self.theme = 'blue'  # blue, red, gold, etc.
        self.status = {'cpu': 0, 'battery': 0, 'network': 0}
        self.glow_intensity = 1.0
        self.setWindowFlags(
            QtCore.Qt.FramelessWindowHint |
            QtCore.Qt.WindowStaysOnTopHint |
            QtCore.Qt.Tool
        )
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
        self.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents)
        self.resize(self.size, self.size)
        self.center_on_screen()
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.update)
        self.timer.start(30)
        self.phase = 0
        self.speaking = False
        self.listening = False
        self.listen_ipc()
        self.sound_level = 0
        self.audio_thread = threading.Thread(target=self.listen_audio, daemon=True)
        self.audio_thread.start()
        self.ambient_thread = threading.Thread(target=self.ambient_glow, daemon=True)
        self.ambient_thread.start()
        self.status_thread = threading.Thread(target=self.update_status, daemon=True)
        self.status_thread.start()

    def set_focus_mode(self, enabled):
        self.focus_mode = enabled
        if enabled:
            self.set_size(520)
            self.center_on_screen(center=True)
            # Minimize all windows for focus mode
            QtWidgets.QApplication.setActiveWindow(self)
        else:
            self.set_size(180)
            self.center_on_screen(center=False)
        self.update()

    def center_on_screen(self, center=False):
        screen = QtWidgets.QApplication.primaryScreen().geometry()
        if center:
            self.move(int((screen.width()-self.size)/2), int((screen.height()-self.size)/2))
        else:
            self.move(screen.width() - self.size - 20, screen.height() - self.size - 40)

    def set_size(self, new_size):
        self.size = new_size
        self.resize(self.size, self.size)
        self.center_on_screen()
        self.update()

    def set_state(self, speaking=False, listening=False):
        self.speaking = speaking
        self.listening = listening
        self.update()

    def listen_ipc(self):
        # Listen for state changes from jarvis.py via UDP socket
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setblocking(False)
        self.sock.bind(('127.0.0.1', 50505))
        self.ipc_timer = QtCore.QTimer()
        self.ipc_timer.timeout.connect(self.check_ipc)
        self.ipc_timer.start(50)

    def check_ipc(self):
        try:
            data, _ = self.sock.recvfrom(1024)
            msg = data.decode().strip()
            if msg == 'speaking':
                self.set_state(speaking=True, listening=False)
            elif msg == 'listening':
                self.set_state(speaking=False, listening=True)
            elif msg == 'idle':
                self.set_state(speaking=False, listening=False)
            elif msg == 'focus':
                self.set_focus_mode(True)
        except BlockingIOError:
            pass

    def ambient_glow(self):
        while True:
            # Animate glow based on time of day
            hour = time.localtime().tm_hour
            self.glow_intensity = 0.7 + 0.3 * abs(math.sin(hour/24 * math.pi))
            time.sleep(10)

    def update_status(self):
        try:
            import psutil
            self.status['cpu'] = int(psutil.cpu_percent())
            battery = psutil.sensors_battery()
            self.status['battery'] = int(battery.percent) if battery else 0
        except Exception:
            self.status['cpu'] = 0
            self.status['battery'] = 0
        self.status['network'] = 100  # Placeholder for network status
        time.sleep(5)

    def listen_audio(self):
        try:
            import sounddevice as sd
            import numpy as np
            def audio_callback(indata, frames, time, status):
                volume_norm = np.linalg.norm(indata) * 10
                self.sound_level = min(volume_norm, 8)
            with sd.InputStream(callback=audio_callback, channels=1, samplerate=16000):
                while True:
                    time.sleep(0.05)
        except Exception as e:
            print(f"[Glyph Overlay] Audio error: {e}")

    def keyPressEvent(self, event):
        if event.key() == QtCore.Qt.Key_Plus:
            self.set_size(self.size + 30)
        elif event.key() == QtCore.Qt.Key_Minus:
            self.set_size(max(120, self.size - 30))
        elif event.key() == QtCore.Qt.Key_C:
            self.theme = 'red' if self.theme == 'blue' else 'blue'
            self.update()
        elif event.key() == QtCore.Qt.Key_H:
            self.hide()
        elif event.key() == QtCore.Qt.Key_S:
            self.show()

    def mousePressEvent(self, event):
        # Toggle focus mode on click
        self.set_focus_mode(not self.focus_mode)
        self.update()

    def contextMenuEvent(self, event):
        menu = QtWidgets.QMenu(self)
        theme_action = menu.addAction("Switch Theme")
        info_action = menu.addAction("Show System Info")
        action = menu.exec_(event.globalPos())
        if action == theme_action:
            self.theme = 'red' if self.theme == 'blue' else 'blue'
            self.update()
        elif action == info_action:
            QtWidgets.QMessageBox.information(self, "System Info",
                f"CPU: {self.status['cpu']}%\nBattery: {self.status['battery']}%\nNetwork: {self.status['network']}%")

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.HighQualityAntialiasing)
        painter.setRenderHint(QtGui.QPainter.SmoothPixmapTransform)
        s = self.size
        center = QtCore.QPointF(s/2, s/2)
        # --- Futuristic glassy background ---
        grad = QtGui.QRadialGradient(center, s*0.55)
        grad.setColorAt(0.0, QtGui.QColor(32, 180, 255, 80))
        grad.setColorAt(0.5, QtGui.QColor(32, 64, 128, 120))
        grad.setColorAt(1.0, QtGui.QColor(16, 28, 44, 180))
        painter.setBrush(QtGui.QBrush(grad))
        painter.setPen(QtCore.Qt.NoPen)
        painter.drawEllipse(int(s*0.05), int(s*0.05), int(s*0.9), int(s*0.9))
        # --- Central exclusion mask (arc reactor zone) ---
        exclusion_radius = int(s*0.20)
        exclusion_rect = QtCore.QRectF(center.x()-exclusion_radius, center.y()-exclusion_radius, exclusion_radius*2, exclusion_radius*2)
        clip_path = QtGui.QPainterPath()
        clip_path.addRect(0, 0, s, s)
        exclusion_path = QtGui.QPainterPath()
        exclusion_path.addEllipse(exclusion_rect)
        clip_path = clip_path.subtracted(exclusion_path)
        # --- Animated rings and waveform ---
        painter.save()
        painter.setClipPath(clip_path)
        ring_radius = int(s*0.45)
        for seg in range(36):
            start_angle = seg*10*16
            color = QtGui.QColor(0,234,255,180 if seg%3==0 else 80)
            painter.setPen(QtGui.QPen(color, int(s*0.028)))
            painter.drawArc(int(s/2-ring_radius), int(s/2-ring_radius), int(ring_radius*2), int(ring_radius*2), start_angle, 7*16)
        # --- Flowing waveform animation (voice-reactive) ---
        waveform_radius = int(s*0.32)
        n_points = 48
        import numpy as np
        t = self.phase
        if hasattr(self, 'voice_level'):
            amp = min(max(self.voice_level, 0.1), 1.0)
        else:
            amp = 0.3 if self.speaking else 0.1
        for i in range(n_points):
            angle = 2*np.pi*i/n_points
            r = waveform_radius + np.sin(angle*2 + t*2)*amp*18 + np.cos(angle*3 + t*3)*amp*8
            x = s/2 + r*np.cos(angle)
            y = s/2 + r*np.sin(angle)
            painter.setPen(QtGui.QPen(QtGui.QColor(0,234,255,120), 2))
            painter.drawPoint(int(x), int(y))
        # --- Rotating highlight arcs ---
        for i in range(3):
            painter.setPen(QtGui.QPen(QtGui.QColor(255,255,255,120), int(s*0.012)))
            painter.drawArc(int(s/2-ring_radius), int(s/2-ring_radius), int(ring_radius*2), int(ring_radius*2), int((self.phase*40+i*120)%360)*16, 40*16)
        inner_radius = int(s*0.28)
        painter.setPen(QtGui.QPen(QtGui.QColor(0,234,255,120), int(s*0.018)))
        painter.drawEllipse(int(s/2-inner_radius), int(s/2-inner_radius), int(inner_radius*2), int(inner_radius*2))
        painter.restore()
        # --- Central arc reactor (drawn above everything, not clipped) ---
        tri_radius = int(s*0.16)
        tri_points = []
        for i in range(3):
            angle = self.phase + i * 2*np.pi/3 - np.pi/2
            x = s/2 + tri_radius * np.cos(angle)
            y = s/2 + tri_radius * np.sin(angle)
            tri_points.append(QtCore.QPointF(x, y))
        triangle = QtGui.QPolygonF(tri_points)
        tri_grad = QtGui.QLinearGradient(tri_points[0], tri_points[1])
        tri_grad.setColorAt(0.0, QtGui.QColor(0,234,255,220))
        tri_grad.setColorAt(1.0, QtGui.QColor(255,255,255,120))
        painter.setBrush(QtGui.QBrush(tri_grad))
        painter.setPen(QtGui.QPen(QtGui.QColor(0,234,255,240), 8))
        painter.drawPolygon(triangle)
        # --- Triangle inner glow, animated ---
        glow_alpha = 80 + int(60*np.sin(self.phase*2))
        painter.setBrush(QtGui.QColor(0,234,255,glow_alpha))
        painter.setPen(QtCore.Qt.NoPen)
        painter.drawPolygon(triangle)
        # --- Central orb, pulsing ---
        orb_grad = QtGui.QRadialGradient(s/2, s/2, s*0.09)
        orb_grad.setColorAt(0.0, QtGui.QColor(255,255,255,220))
        orb_grad.setColorAt(1.0, QtGui.QColor(0,234,255,180))
        painter.setBrush(QtGui.QBrush(orb_grad))
        painter.setPen(QtCore.Qt.NoPen)
        orb_scale = 1.0 + 0.08*np.sin(self.phase*3) if self.speaking else 1.0
        orb_size = int(s*0.12*orb_scale)
        painter.drawEllipse(int(s/2-orb_size/2), int(s/2-orb_size/2), orb_size, orb_size)
        # --- Animate phase ---
        self.phase += 0.03

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    overlay = JarvisGlyphOverlay()
    overlay.show()
    sys.exit(app.exec_())
