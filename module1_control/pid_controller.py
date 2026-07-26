"""带限幅和抗积分饱和的离散PID控制器。"""
from dataclasses import dataclass

@dataclass
class PIDController:
    kp: float
    ki: float
    kd: float
    output_min: float = 0.0
    output_max: float = 100.0
    integral_limit: float = 40.0
    integral: float = 0.0
    previous_error: float | None = None

    def reset(self) -> None:
        self.integral, self.previous_error = 0.0, None

    def update(self, setpoint: float, measured: float, dt: float) -> float:
        dt = max(float(dt), 1e-3)
        error = setpoint - measured
        derivative = 0.0 if self.previous_error is None else (error - self.previous_error) / dt
        candidate_integral = max(-self.integral_limit, min(self.integral_limit, self.integral + error * dt))
        raw = self.kp * error + self.ki * candidate_integral + self.kd * derivative
        output = max(self.output_min, min(self.output_max, raw))
        # 输出饱和且误差继续把输出推向饱和时，不累加积分。
        if output == raw or (output == self.output_max and error < 0) or (output == self.output_min and error > 0):
            self.integral = candidate_integral
        self.previous_error = error
        return output
