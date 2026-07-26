"""膜-精馏耦合控制引擎，UI或脚本均可复用。"""
import time
from pid_controller import PIDController

class ControlEngine:
    def __init__(self, config, plc):
        self.cfg, self.plc = config, plc
        c, p = config["control"], config["control"]["pid"]
        self.pid = PIDController(p["kp"], p["ki"], p["kd"], c["valve_min_pct"], c["valve_max_pct"], p["integral_limit"])
        self.last_time = time.monotonic()
        self.state = "INIT"

    def step(self):
        values = self.plc.read_process(self.cfg["registers"])
        now = time.monotonic(); dt = now - self.last_time; self.last_time = now
        dp = values["membrane_inlet_pressure"] - values["membrane_outlet_pressure"]
        factor = values["feed_flow"] / max(values["retentate_flow"], 1e-6)
        lim = self.cfg["limits"]
        alarm, outputs = [], {"bypass_valve": 0, "feed_pump_hz": 50, "alarm_code": 0}
        if dp >= lim["membrane_dp_trip_mpa"]:
            self.state, alarm = "TRIP", ["膜跨压差超高"]
            self.pid.reset(); outputs.update(distillation_valve_pct=0, feed_pump_hz=0, bypass_valve=1, alarm_code=2)
        elif dp >= lim["membrane_dp_alarm_mpa"]:
            self.state, alarm = "LIMIT", ["膜跨压差高，已降低进料"]
            outputs.update(distillation_valve_pct=self.pid.update(3.5, factor, dt), feed_pump_hz=25, bypass_valve=1, alarm_code=1)
        elif values["feed_flow"] < lim["feed_flow_min_m3h"] or values["retentate_flow"] < lim["retentate_flow_min_m3h"]:
            self.state, alarm = "TRIP", ["流量不足，禁止自动调节"]
            self.pid.reset(); outputs.update(distillation_valve_pct=0, feed_pump_hz=0, bypass_valve=1, alarm_code=3)
        elif values["tower_temperature"] >= lim["tower_temperature_high_c"] or values["tower_level"] >= lim["tower_level_high_pct"]:
            self.state, alarm = "TRIP", ["精馏塔高高限"]
            self.pid.reset(); outputs.update(distillation_valve_pct=0, feed_pump_hz=0, bypass_valve=1, alarm_code=4)
        else:
            self.state, outputs["distillation_valve_pct"] = "RUN", self.pid.update(self.cfg["control"]["target_concentration_factor"], factor, dt)
        self.plc.write_outputs(outputs, self.cfg["outputs"])
        return {**values, "concentration_factor": factor, "dp_mpa": dp, "state": self.state, "alarms": alarm, "outputs": outputs}
