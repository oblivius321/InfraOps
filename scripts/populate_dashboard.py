import urllib.request
import json
import glob
import time
import os
import sys

# Garante que a saída do console aceite caracteres UTF-8 (emojis/acentos) no Windows
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass


API_URL = "http://127.0.0.1:8001/webhooks/zabbix"
PAYLOADS_DIR = os.path.join(os.path.dirname(__file__), "sample_zabbix_payloads", "*.json")

def send_payload(filepath: str):
    print(f"Lendo payload: {os.path.basename(filepath)}...")
    with open(filepath, "r", encoding="utf-8") as f:
        data = f.read()
    
    req = urllib.request.Request(API_URL, data=data.encode('utf-8'))
    req.add_header('Content-Type', 'application/json')
    req.add_header('X-InfraOps-Token', 'infraops-secret-zabbix-token-2026')
    
    try:
        response = urllib.request.urlopen(req)
        print(f"✅ Sucesso! Status {response.getcode()}")
    except urllib.error.HTTPError as e:
        print(f"❌ Falha: HTTP Error {e.code} - {e.reason}")
    except Exception as e:
        print(f"❌ Falha na conexão: {str(e)}")

def main():
    print("🚀 Iniciando população do dashboard InfraOps...")
    print(f"URL Alvo: {API_URL}")
    files = glob.glob(PAYLOADS_DIR)
    
    if not files:
        print("Nenhum arquivo JSON de exemplo encontrado.")
        return
        
    for file in files:
        send_payload(file)
        time.sleep(1)  # Pequeno delay para a UI reagir sequencialmente
        
    print("🎉 Dashboard populado com sucesso! Verifique o painel React.")

if __name__ == "__main__":
    main()
