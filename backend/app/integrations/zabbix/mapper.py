from typing import Any, Dict

def map_zabbix_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Traduz o payload bruto vindo do webhook do Zabbix para o formato interno.
    
    Campos extraídos com prioridade:
    - host: host -> host_name -> HOST.NAME
    - trigger: trigger -> trigger_name -> event_name -> EVENT.NAME -> TRIGGER.NAME
    - severity: severity -> trigger_severity -> TRIGGER.SEVERITY
    - timestamp: timestamp -> event_time -> (date + time) -> (EVENT.DATE + EVENT.TIME)
    
    Qualquer outro campo extra é armazenado na chave 'metadata'.
    """
    consumed_keys = set()
    mapped = {}

    # 1. Host
    host_keys = ["host", "host_name", "HOST.NAME"]
    for k in host_keys:
        if k in payload and payload[k] is not None:
            mapped["host"] = payload[k]
            consumed_keys.add(k)
            break

    # 2. Trigger
    trigger_keys = ["trigger", "trigger_name", "event_name", "EVENT.NAME", "TRIGGER.NAME"]
    for k in trigger_keys:
        if k in payload and payload[k] is not None:
            mapped["trigger"] = payload[k]
            consumed_keys.add(k)
            break

    # 3. Severity
    severity_keys = ["severity", "trigger_severity", "TRIGGER.SEVERITY"]
    for k in severity_keys:
        if k in payload and payload[k] is not None:
            mapped["severity"] = payload[k]
            consumed_keys.add(k)
            break

    # 4. Timestamp
    timestamp_keys = ["timestamp", "event_time"]
    found_ts = False
    for k in timestamp_keys:
        if k in payload and payload[k] is not None:
            mapped["timestamp"] = payload[k]
            consumed_keys.add(k)
            found_ts = True
            break
            
    if not found_ts:
        # Combinação de date + time
        if "date" in payload and "time" in payload:
            mapped["timestamp"] = f"{payload['date']} {payload['time']}".strip()
            consumed_keys.add("date")
            consumed_keys.add("time")
        # Combinação de EVENT.DATE + EVENT.TIME
        elif "EVENT.DATE" in payload and "EVENT.TIME" in payload:
            mapped["timestamp"] = f"{payload['EVENT.DATE']} {payload['EVENT.TIME']}".strip()
            consumed_keys.add("EVENT.DATE")
            consumed_keys.add("EVENT.TIME")

    # 5. Metadados extras
    metadata = {"source": "zabbix"}
    for k, v in payload.items():
        if k not in consumed_keys:
            metadata[k] = v
            
    mapped["metadata"] = metadata
    return mapped
