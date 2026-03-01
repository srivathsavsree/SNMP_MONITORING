from config import CPU_WARN, CPU_CRIT, TEMP_WARN, TEMP_CRIT


def _to_int(value, fallback=0):
    try:
        if value is None:
            return fallback
        return int(float(value))
    except (ValueError, TypeError):
        return fallback


def predict_status(data):
    cpu = _to_int(data.get("CPU_Utilization"))
    temp = _to_int(data.get("Temperature"))

    if cpu > CPU_CRIT or temp > TEMP_CRIT:
        return "CRITICAL"
    elif cpu > CPU_WARN or temp > TEMP_WARN:
        return "WARNING"
    else:
        return "HEALTHY"
