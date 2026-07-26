import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import pandas as pd, streamlit as st
from calculations.energy_model import calculate_energy
from calculations.cost_model import compare_cost

st.set_page_config(page_title="芳烃尾液回收能效",layout="wide"); st.title("芳烃尾液回收能效分析平台")
file=st.file_uploader("上传DCS CSV",type="csv")
df=pd.read_csv(file) if file else pd.read_csv(pathlib.Path(__file__).parent/"data/sample_dcs_data.csv")
product=float(df["product_t"].sum()); energy=calculate_energy(df,product); cost=compare_cost(energy,product)
c1,c2,c3=st.columns(3); c1.metric("单位综合能耗",f"{energy['total_kwh_per_t']:.1f} kWh/t"); c2.metric("膜工艺成本",f"{cost['membrane_yuan_per_t']:.1f} 元/t"); c3.metric("相对节省",f"{cost['saving_yuan_per_t']:.1f} 元/t")
st.line_chart(df.set_index("timestamp")[["membrane_power_kwh","distillation_power_kwh","recovery_pct"]]); st.dataframe(df,use_container_width=True)
