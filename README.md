# 膜分离-精馏协同工艺自动化软件套件

本仓库包含四个可独立运行的模块，面向树莓派/工控机、PLC、Arduino 和 DCS 导出数据。Python要求 3.10 或更高版本。

## 快速开始

```bash
python -m venv .venv
.venv\\Scripts\\activate       # Linux: source .venv/bin/activate
pip install -r requirements.txt
python module1_control/main_control.py --config module1_control/config.yaml --sim
streamlit run module3_energy/energy_dashboard.py
python module4_lifetime/lifetime_prediction/train_model.py --input module4_lifetime/lifetime_prediction/sample_data.csv
```

默认使用模拟PLC，不会连接或写入现场设备。接入现场前必须由仪表/自控工程师核对 `config.yaml` 中的寄存器地址、字节序、量程、失联策略和阀门安全位。任何自动控制上线前都应在PLC侧保留硬联锁和手动旁路。

## 目录

- `module1_control/`: Modbus TCP采集、PID浓缩倍数控制、联锁和PyQt5界面。
- `module2_ultrasonic/`: Arduino清洗时序和Python串口日志记录。
- `module3_energy/`: Streamlit能效、成本、碳排放分析与PDF报告。
- `module4_lifetime/`: 通量退化模型、寿命预测和报警建议。

## 现场假设

浓缩倍数定义为 `进料流量 / 截留液流量`。模块一控制输出为精馏塔进料阀开度，默认4-20mA数据已在PLC中换算为工程量。通信采用Modbus TCP holding register；具体寄存器需按PLC实际映射修改。

## 安全边界

这是通用示例和控制软件骨架，不替代工艺包、SIL评估、PLC安全程序或现场调试。模拟模式是默认入口，真实写入必须显式关闭 `simulation` 并完成联锁验证。
## Project Status

This project is currently at pilot validation stage. No commercial sales or investment have been received.

## Competition

Entry for 2026 China-U.S. Youth Maker Competition

## License

MIT License
