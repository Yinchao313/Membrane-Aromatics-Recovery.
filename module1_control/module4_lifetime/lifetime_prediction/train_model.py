import argparse, pathlib, joblib, pandas as pd
from sklearn.linear_model import LinearRegression

def main():
    p=argparse.ArgumentParser(); p.add_argument("--input",required=True); p.add_argument("--output",default="lifetime_model.pkl"); a=p.parse_args(); df=pd.read_csv(a.input); model=LinearRegression().fit(df[["day"]],df["flux"]); joblib.dump(model,a.output); print(f"模型已保存: {a.output}; 衰减斜率={model.coef_[0]:.4f} flux/day")
if __name__=="__main__": main()
