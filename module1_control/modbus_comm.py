"""PLC通信封装。默认模拟模式用于离线调试；真实模式只读采集并按白名单写入。"""
import math, random, time
from typing import Any

try:
    from pymodbus.client import ModbusTcpClient
except ImportError:
    ModbusTcpClient = None

class ModbusPLC:
    def __init__(self, config: dict, simulation: bool | None = None):
        plc = config["plc"]
        self.simulation = plc.get("simulation", True) if simulation is None else simulation
        self.host, self.port, self.unit = plc["host"], plc["port"], plc["unit_id"]
        self.timeout = plc.get("timeout_s", 2)
        self.client = None
        self.t = 0.0
        self.last_outputs: dict[str, float] = {}

    def connect(self) -> bool:
        if self.simulation: return True
        if ModbusTcpClient is None: raise RuntimeError("请安装 pymodbus")
        self.client = ModbusTcpClient(self.host, port=self.port, timeout=self.timeout)
        return bool(self.client.connect())

    def close(self) -> None:
        if self.client: self.client.close()

    def read_process(self, registers: dict) -> dict[str, float]:
        if self.simulation:
            self.t += 0.1
            return {"membrane_inlet_pressure": 0.62 + 0.01 * math.sin(self.t),
                    "membrane_outlet_pressure": 0.36 + 0.01 * math.sin(self.t),
                    "feed_flow": 3.50 + 0.10 * math.sin(self.t / 3),
                    "retentate_flow": 1.00 + 0.02 * math.sin(self.t / 2),
                    "tower_temperature": 82.0 + 1.0 * math.sin(self.t / 4),
                    "tower_level": 52.0 + 2.0 * math.sin(self.t / 5)}
        result = {}
        for name, item in registers.items():
            rr = self.client.read_holding_registers(address=item["address"], count=2, slave=self.unit)
            if rr.isError(): raise ConnectionError(f"读取寄存器失败: {name}")
            regs = rr.registers
            raw = (regs[0] << 16) | regs[1]
            import struct
            value = struct.unpack(">f", raw.to_bytes(4, "big"))[0] if item.get("type") == "float32" else raw
            result[name] = value * item.get("scale", 1.0)
        return result

    def write_outputs(self, outputs: dict[str, float], mapping: dict) -> None:
        self.last_outputs.update(outputs)
        if self.simulation: return
        for name, value in outputs.items():
            address = mapping[name]["address"]
            self.client.write_register(address=address, value=max(0, min(65535, int(value))), slave=self.unit)
