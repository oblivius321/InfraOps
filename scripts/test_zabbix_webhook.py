import argparse
import json
import sys
import requests

def main():
    # Evita erros de codec ao printar emojis no console do Windows
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Testador local de webhook do Zabbix para o InfraOps.")
    parser.add_argument("file", help="Caminho do arquivo JSON contendo o payload Zabbix.")
    parser.add_argument("--url", default="http://localhost:8000/webhooks/zabbix", help="URL do endpoint de webhook (padrão: http://localhost:8000/webhooks/zabbix).")
    parser.add_argument("--token", help="Token de autorização para o header X-InfraOps-Token.")
    parser.add_argument("--full", action="store_true", help="Imprimir o payload JSON completo retornado da API.")
    
    args = parser.parse_args()

    # 1. Carregar JSON do arquivo
    try:
        with open(args.file, "r", encoding="utf-8") as f:
            payload = json.load(f)
    except FileNotFoundError:
        print(f"ERRO: Arquivo não encontrado: {args.file}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"ERRO: O arquivo {args.file} não contém um JSON válido: {str(e)}", file=sys.stderr)
        sys.exit(1)

    # 2. Configurar Headers
    headers = {"Content-Type": "application/json"}
    if args.token:
        headers["X-InfraOps-Token"] = args.token

    print(f"Enviando payload {args.file} para {args.url}...")

    # 3. Disparar POST HTTP
    try:
        response = requests.post(args.url, json=payload, headers=headers)
    except requests.exceptions.ConnectionError as e:
        print(f"ERRO: Falha ao conectar ao servidor do InfraOps em {args.url}: {str(e)}", file=sys.stderr)
        sys.exit(1)
    except requests.exceptions.RequestException as e:
        print(f"ERRO: Falha inesperada de requisição: {str(e)}", file=sys.stderr)
        sys.exit(1)

    # 4. Imprimir status HTTP
    print(f"Status HTTP: {response.status_code}")

    if not (200 <= response.status_code < 300):
        print(f"ERRO: O servidor retornou um código de erro: {response.text}", file=sys.stderr)
        sys.exit(1)

    # 5. Processar Resposta JSON
    try:
        data = response.json()
    except ValueError as e:
        print(f"ERRO: A resposta do servidor não é um JSON válido: {str(e)}", file=sys.stderr)
        sys.exit(1)

    # 6. Imprimir Resumos ou Payload completo
    if args.full:
        print("\nResposta JSON completa:")
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        # Extrair dados interessantes
        analysis = data.get("analysis_result", {})
        active_channels = data.get("active_channels", [])
        finished_reports = data.get("finished_reports", {})
        
        normalized = analysis.get("normalized_alert", {})
        decision = analysis.get("decision", {})

        print("\n=== Resumo do Processamento ===")
        print(f"Host: {normalized.get('host')}")
        print(f"Trigger: {normalized.get('trigger')}")
        print(f"Categoria Classificada: {analysis.get('category')}")
        print(f"Grau de Risco: {decision.get('risk')} {decision.get('icon', '')}")
        print(f"Canais de Notificação Ativos: {', '.join(active_channels)}")
        print("\nRelatórios Finais:")
        
        for channel in active_channels:
            report = finished_reports.get(channel)
            if not report:
                print(f"  - Canal {channel}: FinishedReport ausente!")
                continue
                
            used_llm = report.get("used_llm")
            fallback = report.get("fallback_used")
            time_ms = report.get("generation_time_ms")
            
            status_str = "Polido pela LLM" if used_llm else "Fallback acionado"
            time_str = f" ({time_ms} ms)" if time_ms is not None else ""
            print(f"  - [{channel.upper()}] Status: {status_str}{time_str}")
            if fallback:
                print(f"    Motivo Fallback: {report.get('fallback_reason')}")
                
        print("\nHashes de Auditoria:")
        print(f"  content_checksum: {analysis.get('content_checksum')}")
        print(f"  execution_checksum: {analysis.get('execution_checksum')}")

    sys.exit(0)

if __name__ == "__main__":
    main()
