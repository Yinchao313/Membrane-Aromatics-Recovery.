def build_alert(remaining_days, recovery_rate=None):
    alerts=[]
    if remaining_days < 30: alerts.append("预计剩余寿命小于30天")
    if recovery_rate is not None and recovery_rate < 80: alerts.append("清洗恢复率低于80%，建议增加清洗频率")
    return alerts
