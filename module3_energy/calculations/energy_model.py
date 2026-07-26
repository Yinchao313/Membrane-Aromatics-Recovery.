"""能耗与碳排放计算，输入DataFrame列名见sample_dcs_data.csv。"""
import pandas as pd

def calculate_energy(df: pd.DataFrame, product_t: float, electricity_factor=0.5703, steam_factor=0.11):
    electricity_kwh=df["membrane_power_kwh"].sum()+df["distillation_power_kwh"].sum()
    steam_t=df["steam_t"].sum()
    return {"electricity_kwh":electricity_kwh,"steam_t":steam_t,"total_kwh_per_t":(electricity_kwh+steam_t*steam_factor)/max(product_t,1e-9),"carbon_kg":electricity_kwh*electricity_factor+steam_t*1000*steam_factor}
