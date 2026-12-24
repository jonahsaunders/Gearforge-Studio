"""Native Qt CAD mesh viewer; no GPU, embedded browser or network dependency."""
from __future__ import annotations

import math
import time
from functools import lru_cache

from PySide6.QtCore import QEvent, QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF, QTransform
from PySide6.QtWidgets import QWidget

from .geometry import involute_outline
from .simulation import SimulationClock, part_motion, shaft_rates


@lru_cache(maxsize=96)
def _outline(teeth, module, pressure, backlash, helix, internal):
    points = involute_outline(teeth, module, pressure, backlash, helix, internal, samples=6)
    return QPolygonF([QPointF(x, y) for x, y in points])


def _prepare_mesh(mesh):
    """Keep static geometry in part-local coordinates across frames."""
    import numpy as np
    pivot = np.asarray(mesh["center"], dtype=float)
    vertices = np.asarray(mesh["vertices"], dtype=float).reshape(-1, 3) - pivot
    triangles = np.asarray(mesh["triangles"], dtype=int).reshape(-1, 3)
    faces = vertices[triangles]
    normals = np.cross(faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0])
    lengths = np.linalg.norm(normals, axis=1)
    normals /= np.where(lengths == 0, 1, lengths)[:, None]
    translucent = mesh["name"] in ("housing", "lid")
    # Lighting spans 58% of an 8-bit channel. Prebuild brushes once per part.
    shades = np.linspace(.42, 1., 256)[:, None] * np.asarray(mesh["color"]) * 255
    colors = [QColor(*rgb, 85 if translucent else 255)
              for rgb in shades.clip(0, 255).astype(int).tolist()]
    return mesh, pivot, vertices, triangles, normals, translucent, colors


class AssemblyViewer(QWidget):
    timeChanged = Signal(float)
    playbackChanged = Signal(bool)
    def __init__(self,parent=None):
        super().__init__(parent)
        self.setMinimumSize(380,220)
        self.candidate = None
        self.meshes = []
        self.yaw, self.pitch, self.zoom = -.65, .95, 1.
        self.explode = 0.
        self.show_housing = False
        self.phase = 0.
        self.clock = SimulationClock()
        self.reduced_motion = False
        self.playback_allowed = True
        self.backlash_mm = .2
        self._mesh_cache = []
        self.last_pos = None
        self.timer = QTimer(self)
        self.timer.setInterval(50)
        self.timer.timeout.connect(self._tick)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setAccessibleName("Gearbox assembly viewer")
        self.setAccessibleDescription("Rigid-body kinematic preview. Arrow keys orbit, plus and minus zoom, R resets, Space toggles playback. No elastic contact simulation.")
        self.setToolTip(self.accessibleDescription()+" Drag to orbit; scroll to zoom.")

    def set_candidate(self,c):
        self.animate(False)
        self.candidate,self.meshes,self.phase = c,[],0
        self.playback_allowed = True
        self._mesh_cache = []
        self.clock = SimulationClock(c.stages[0].input_rpm if c else 1200.)
        self.timeChanged.emit(0.)
        self.update()

    def set_meshes(self,meshes):
        self._mesh_cache = [_prepare_mesh(mesh) for mesh in meshes]
        self.meshes = meshes
        self.update()

    def set_view(self, name):
        self.yaw, self.pitch = {
            "Isometric": (-math.pi / 4, math.acos(1 / math.sqrt(3))),
            "Top": (0., 0.), "Front": (0., math.pi / 2), "Right": (math.pi / 2, math.pi / 2)
        }[name]
        self.zoom = 1.
        self.update()

    def reset_view(self):
        self.yaw, self.pitch, self.zoom = -.65, .95, 1.
        self.update()

    def hideEvent(self, event):
        self.animate(False)
        super().hideEvent(event)

    def event(self, event):
        if event.type() == QEvent.NativeGesture and event.gestureType() == Qt.ZoomNativeGesture:
            self.zoom = max(.4, min(3., self.zoom * (1 + event.value())))
            self.update()
            return True
        return super().event(event)

    def _tick(self):
        now = time.monotonic()
        self.clock.advance(max(0.,now-self._last_tick))
        self._last_tick = now
        self.phase = self.clock.input_angle
        self.timeChanged.emit(self.clock.time_s)
        self.update()

    def animate(self,active):
        if active and self.playback_allowed and self.candidate and self.candidate.export_level != "concept" and not self.reduced_motion:
            self._last_tick = time.monotonic()
            self.timer.start()
        else:
            self.timer.stop()
        self.playbackChanged.emit(self.timer.isActive())

    def seek(self,seconds):
        self.animate(False)
        self.clock.seek(seconds);self.phase=self.clock.input_angle
        self.timeChanged.emit(self.clock.time_s);self.update()

    def step(self):
        self.animate(False)
        if self.playback_allowed and self.candidate and self.candidate.export_level != "concept":
            self.clock.step_angle(2*math.pi/self.candidate.stages[0].driver.teeth * (1 if self.clock.speed_factor >= 0 else -1))
            self.phase=self.clock.input_angle;self.timeChanged.emit(self.clock.time_s);self.update()

    def keyPressEvent(self,event):
        key=event.key()
        if key==Qt.Key_Space:self.animate(not self.timer.isActive())
        elif key==Qt.Key_R:self.reset_view()
        elif key in (Qt.Key_Plus,Qt.Key_Equal):self.zoom=min(3,self.zoom*1.12)
        elif key==Qt.Key_Minus:self.zoom=max(.4,self.zoom/1.12)
        elif key in (Qt.Key_Left,Qt.Key_Right):self.yaw+=.1 if key==Qt.Key_Right else -.1
        elif key in (Qt.Key_Up,Qt.Key_Down):self.pitch=max(0.,min(math.pi/2,self.pitch+(.08 if key==Qt.Key_Up else -.08)))
        else:super().keyPressEvent(event);return
        self.update();event.accept()

    def focusInEvent(self,event):
        super().focusInEvent(event);self.update()

    def focusOutEvent(self,event):
        super().focusOutEvent(event);self.update()

    def mousePressEvent(self,event):
        self.setFocus(Qt.MouseFocusReason)
        self.last_pos=event.position()

    def mouseMoveEvent(self,event):
        if self.last_pos is not None:
            delta=event.position()-self.last_pos
            self.yaw += delta.x()*.01
            self.pitch = max(0.,min(math.pi/2,self.pitch+delta.y()*.008))
            self.last_pos=event.position()
            self.update()

    def mouseReleaseEvent(self,event):
        self.last_pos=None

    def wheelEvent(self,event):
        delta = event.angleDelta().y()
        if not delta:
            event.ignore()
            return
        self.zoom = max(.4, min(3., self.zoom * 1.12 ** max(-10., min(10., delta / 120.))))
        self.update()

    def paintEvent(self,event):
        painter=QPainter(self)
        painter.fillRect(self.rect(),QColor("#111a27"))
        painter.setPen(QPen(QColor("#1b2a3b"),1))
        for x in range(0,self.width(),30):painter.drawLine(x,0,x,self.height())
        for y in range(0,self.height(),30):painter.drawLine(0,y,self.width(),y)
        painter.save()
        painter.setClipRect(self.rect().adjusted(0, 32, 0, -34))
        if self.candidate is None:
            painter.restore()
            painter.setRenderHint(QPainter.Antialiasing)
            center = self.rect().center()
            for x, teeth, color, angle in [(-36, 20, "#36cbb0", 0), (24, 30, "#629cef", 6)]:
                transform = QTransform().translate(center.x() + x, center.y() - 24).rotate(angle)
                painter.setPen(QPen(QColor(color), 1.5))
                painter.drawPolygon(transform.map(_outline(teeth, 2.4, 20., .2, 0., False)))
                painter.drawEllipse(QPointF(center.x() + x, center.y() - 24), 8, 8)
            painter.setPen(QColor("#c0ccdd"))
            painter.drawText(self.rect().adjusted(12, center.y()+34, -12, -8),
                             Qt.AlignHCenter | Qt.AlignTop | Qt.TextWordWrap,
                             "Set requirements, then choose Generate designs.")
            if self.hasFocus():
                painter.setPen(QPen(QColor("#b9d9ff"), 3))
                painter.drawRect(self.rect().adjusted(2, 2, -3, -3))
            return
        if self.meshes:
            self._draw_mesh(painter)
        else:
            painter.setRenderHint(QPainter.Antialiasing)
            self._draw_layout(painter)
        painter.restore()
        if self.hasFocus():
            painter.setPen(QPen(QColor("#b9d9ff"), 3))
            painter.drawRect(self.rect().adjusted(2, 2, -3, -3))
        painter.setPen(QColor("#c0ccdd"))
        text=("Rigid-body CAD" if self.meshes else "Layout")+" · contact unvalidated"
        painter.drawText(16,self.height()-17,text)
        painter.setPen(QColor("#e4ac55"))
        painter.drawText(16,24,"CONCEPT" if self.candidate.export_level=="concept" else "PROTOTYPE")

    def _draw_layout(self,p):
        c=self.candidate
        sx,sy,_=c.size_mm
        scale=min((self.width()-80)/sx,(self.height()-70)/sy)*self.zoom
        ox,oy=(self.width()-sx*scale)/2,(self.height()-sy*scale)/2
        p.setPen(QPen(QColor("#394a61"),2))
        p.setBrush(QColor("#162231"))
        p.drawRoundedRect(QRectF(ox,oy,sx*scale,sy*scale),12,12)
        if c.export_level=="concept":
            p.setPen(QColor("#83a2c2"))
            p.drawText(QRectF(ox+10,oy+10,sx*scale-20,sy*scale-20),Qt.AlignCenter,
                       f"{c.family.title()} packaging concept\n{c.ratio:.3g}:1 reduction\nDetailed tooth geometry required")
            return
        for item in c.layout:
            s=c.stages[item["stage"]]
            g=s.planet if item["role"]=="planet" else (s.driver if item["role"]=="driver" else s.driven)
            angle=math.radians(item["rotation_deg"])
            cx,cy=item["x"],item["y"]
            spin,(dx,dy)=part_motion(c,item["name"],item["shaft"],(cx,cy,0),self.phase)
            angle+=spin;cx+=dx;cy+=dy
            outline = _outline(g.teeth, g.module_mm, g.pressure_deg,
                               self.backlash_mm if g.source == "print" else .1,
                               g.helix_deg, g.internal)
            transform = QTransform().translate(ox + cx*scale, oy + cy*scale)
            polygon = transform.scale(scale, scale).rotateRadians(angle).map(outline)
            color=QColor("#4284df" if item["role"]=="driven" else "#20bfa3")
            p.setPen(QPen(color,1.3))
            fill=QColor(color);fill.setAlpha(45)
            p.setBrush(fill)
            if g.internal:
                p.drawEllipse(QPointF(ox+cx*scale,oy+cy*scale),g.outer_mm*scale/2,g.outer_mm*scale/2)
                p.setBrush(QColor("#162231"))
            p.drawPolygon(polygon)
            p.setBrush(QColor("#111a27"))
            if g.bore_mm:
                p.drawEllipse(QPointF(ox+cx*scale,oy+cy*scale),g.bore_mm*scale/2,g.bore_mm*scale/2)
            if item["role"]!="driven" or not g.internal:
                p.setPen(QColor("#ccdae9"))
                p.drawText(QPointF(ox+cx*scale+7,oy+cy*scale-7),str(g.teeth)+"T")

    def _draw_mesh(self,p):
        import numpy as np
        sx,sy,sz=self.candidate.size_mm
        center=np.array([sx/2,sy/2,sz/2])
        cy,syaw,cp,sp=math.cos(self.yaw),math.sin(self.yaw),math.cos(self.pitch),math.sin(self.pitch)
        rz=np.array([[cy,-syaw,0],[syaw,cy,0],[0,0,1]])
        rx=np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])
        matrix=rx@rz
        scale=min((self.width()-80)/(sx+sz*.4),(self.height()-70)/(sy+sz*.7))*self.zoom
        faces = []
        light = np.array([-.25, -.45, 1.])
        light /= np.linalg.norm(light)
        origin = np.array([self.width()/2, self.height()/2])
        for mesh, pivot, vertices, tri, normals, translucent, colors in self._mesh_cache:
            if mesh["name"] in ("housing","lid") and not self.show_housing:continue
            spin,(dx,dy)=part_motion(self.candidate,mesh["name"],mesh["shaft"],mesh["center"],self.phase)
            rotation=np.array([[math.cos(spin),-math.sin(spin),0],[math.sin(spin),math.cos(spin),0],[0,0,1]])
            transform = matrix @ rotation
            projected_normals = normals @ transform.T
            visible = np.ones(len(tri), dtype=bool) if translucent else projected_normals[:, 2] > 0
            if not visible.any():
                continue
            offset = (pivot - center) * (1 + self.explode * .35) + [dx, dy, 0]
            vs = vertices @ transform.T + matrix @ offset
            indices = tri[visible]
            depth = vs[:, 2][indices].mean(axis=1)
            shades = np.rint((projected_normals[visible] @ light).clip(0, 1) * 255).astype(int)
            screen = vs[:, :2] * [scale, -scale] + origin
            points = [QPointF(x, y) for x, y in screen.tolist()]
            for z, (a, b, c), shade in zip(depth.tolist(), indices.tolist(), shades.tolist()):
                faces.append((z, (points[a], points[b], points[c]), colors[shade]))
        p.setPen(Qt.NoPen)
        previous = None
        for _, points, color in sorted(faces, key=lambda f: f[0]):
            if color is not previous:
                p.setBrush(color)
                previous = color
            p.drawConvexPolygon(points)
