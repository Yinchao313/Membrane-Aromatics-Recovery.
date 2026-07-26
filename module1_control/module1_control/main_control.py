import argparse, time, yaml
from modbus_comm import ModbusPLC
from control_engine import ControlEngine

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--config", default="config.yaml"); ap.add_argument("--sim", action="store_true")
    args = ap.parse_args()
    with open(args.config, encoding="utf-8") as f: cfg = yaml.safe_load(f)
    plc = ModbusPLC(cfg, simulation=True if args.sim else None)
    if not plc.connect(): raise SystemExit("PLC连接失败")
    engine = ControlEngine(cfg, plc)
    try:
        while True:
            data = engine.step(); print(f"状态={data['state']} 浓缩倍数={data['concentration_factor']:.2f} 跨压={data['dp_mpa']:.3f}MPa 阀={data['outputs'].get('distillation_valve_pct', 0):.1f}%")
            time.sleep(cfg["control"]["cycle_s"])
    except KeyboardInterrupt: pass
    finally: plc.close()
if __name__ == "__main__": main()
