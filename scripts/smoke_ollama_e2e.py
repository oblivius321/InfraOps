import os
import sys

# Garante que o diretório raiz está no path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.engine.pipeline import process_alert

def main():
    # Evita erros de codec ao printar emojis no console do Windows
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("======================================================")
    print("InfraOps - Ollama E2E Smoke Test")
    print("======================================================")

    
    # 1. Montar payload de alerta de exemplo
    alert_payload = {
        "host": "WEB01",
        "trigger": "Disk space low on /dev/sda1",
        "severity": "high",
        "timestamp": "2026-06-18T07:40:00Z"
    }
    
    print("\nProcessing alert...")
    
    try:
        # 2. Executar o pipeline real
        result = process_alert(alert_payload)
        
        # 3. Extrair dados do resultado
        analysis = result["analysis_result"]
        active_channels = result["active_channels"]
        finished_reports = result["finished_reports"]
        
        # 4. Imprimir no terminal
        print(f"Active channels: {', '.join(active_channels)}")
        print("------------------------------------------------------")
        
        for channel in active_channels:
            report = finished_reports.get(channel)
            if not report:
                print(f"\nChannel: {channel} - Error: FinishedReport not generated!")
                continue
                
            print(f"\nChannel: {channel}")
            print(f"Used LLM: {str(report.get('used_llm')).lower()}")
            print(f"Fallback: {str(report.get('fallback_used')).lower()}")
            if report.get('fallback_used'):
                print(f"Fallback reason: {report.get('fallback_reason')}")
            
            gen_time = report.get('generation_time_ms')
            print(f"Generation time: {gen_time} ms" if gen_time is not None else "Generation time: N/A")
            
            # Se for telegram, imprime o conteúdo completo
            if channel == "telegram":
                print("\nContent:")
                print(report.get("content"))
                print("------------------------------------------------------")
                
        print("\nAudit:")
        print(f"content_checksum: {analysis.get('content_checksum')}")
        print(f"execution_checksum: {analysis.get('execution_checksum')}")
        
    except Exception as e:
        print(f"\nCRITICAL ERROR: The pipeline execution crashed! Detail: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
