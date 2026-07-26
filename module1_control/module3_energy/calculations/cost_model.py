def compare_cost(energy, product_t, electricity_price=0.75, steam_price=220.0, traditional_kwh_per_t=180.0):
    membrane=energy["electricity_kwh"]*electricity_price+energy["steam_t"]*steam_price
    traditional=product_t*traditional_kwh_per_t*electricity_price
    return {"membrane_yuan_per_t":membrane/max(product_t,1e-9),"traditional_yuan_per_t":traditional/max(product_t,1e-9),"saving_yuan_per_t":(traditional-membrane)/max(product_t,1e-9)}
