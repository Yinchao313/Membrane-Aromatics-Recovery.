import sys, yaml
from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import QApplication, QGridLayout, QLabel, QMainWindow, QPushButton, QWidget
from modbus_comm import ModbusPLC
from control_engine import ControlEngine

class Dashboard(QMainWindow):
    def __init__(self, cfg):
        super().__init__(); self.setWindowTitle("膜分离-精馏协同控制 V1.0"); self.engine = ControlEngine(cfg, ModbusPLC(cfg, simulation=True)); self.engine.plc.connect()
        self.labels = {}; grid = QGridLayout(); names = [("state","状态"),("concentration_factor","膜浓缩倍数"),("dp_mpa","跨膜压差 MPa"),("feed_flow","进料流量 m3/h"),("tower_temperature","塔温 C"),("tower_level","塔液位 %"),("valve","精馏阀 %"),("alarms","联锁")]
        for row, (key, title) in enumerate(names): grid.addWidget(QLabel(title), row, 0); self.labels[key] = QLabel("-"); grid.addWidget(self.labels[key], row, 1)
        self.stop = QPushButton("模拟急停"); self.stop.clicked.connect(self.emergency_stop); grid.addWidget(self.stop, 8, 0, 1, 2)
        root=QWidget(); root.setLayout(grid); self.setCentralWidget(root); self.timer=QTimer(self); self.timer.timeout.connect(self.refresh); self.timer.start(1000)
    def emergency_stop(self): self.engine.state="TRIP"; self.engine.pid.reset(); self.engine.plc.write_outputs({"distillation_valve_pct":0,"feed_pump_hz":0,"bypass_valve":1,"alarm_code":99}, self.engine.cfg["outputs"])
    def refresh(self):
        d=self.engine.step()
        for k in ("state","concentration_factor","dp_mpa","feed_flow","tower_temperature","tower_level"): self.labels[k].setText(str(d[k]) if isinstance(d[k],str) else f"{d[k]:.2f}")
        self.labels["valve"].setText(f"{d['outputs'].get('distillation_valve_pct',0):.1f}"); self.labels["alarms"].setText("; ".join(d["alarms"]) or "正常")
if __name__ == "__main__":
    with open("module1_control/config.yaml",encoding="utf-8") as f: config=yaml.safe_load(f)
    app=QApplication(sys.argv); w=Dashboard(config); w.show(); sys.exit(app.exec_())
