import argparse, pathlib, pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas
import sys; sys.path.insert(0,str(pathlib.Path(__file__).parents[1]))
from calculations.energy_model import calculate_energy
from calculations.cost_model import compare_cost

def main():
    p=argparse.ArgumentParser(); p.add_argument("--input",required=True); p.add_argument("--output",default="energy_report.pdf"); a=p.parse_args(); df=pd.read_csv(a.input); e=calculate_energy(df,df.product_t.sum()); c=compare_cost(e,df.product_t.sum()); pdf=Canvas(a.output,pagesize=A4); pdf.setFont("Helvetica",14); pdf.drawString(60,780,"芳烃尾液回收能效分析报告"); pdf.setFont("Helvetica",10); y=740
    for line in [f"产品量: {df.product_t.sum():.2f} t",f"单位综合能耗: {e['total_kwh_per_t']:.2f} kWh/t",f"单位碳排放: {e['carbon_kg']/df.product_t.sum():.2f} kg/t",f"膜工艺成本: {c['membrane_yuan_per_t']:.2f} 元/t",f"相对传统工艺节省: {c['saving_yuan_per_t']:.2f} 元/t"]: pdf.drawString(60,y,line); y-=24
    pdf.save()
if __name__=="__main__": main()
