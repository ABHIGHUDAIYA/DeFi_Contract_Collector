import pandas as pd
import requests
import json
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

# --- Configuration ---
API_KEY = "YOUR_API_KEY_HERE"
INPUT_FILE = 'contracts_found_by_api.csv'
OUTPUT_FILE = 'final_protocol_dataset.json'
MAX_WORKERS = 5

EXPLORER_API_URLS = {
    "ethereum": "https://api.etherscan.io/api",
    "polygon": "https://api.polygonscan.com/api",
    "arbitrum": "https://api.arbiscan.io/api",
    "bsc": "https://api.bscscan.com/api",
    "optimism": "https://api-optimistic.etherscan.io/api",
    "avalanche": "https://api.snowtrace.io/api",
    "fantom": "https://api.ftmscan.com/api",
}

def get_contract_details(contract_info):
    """Fetches a contract's ABI and name. Takes a dictionary as input."""
    address, network = contract_info['address'], contract_info['network']
    
    base_url = EXPLORER_API_URLS.get(network.lower())
    if not base_url:
        return {"name": "Unsupported Network", "abi": None, "verified": False}

    params = {"module": "contract", "action": "getsourcecode", "address": address, "apikey": API_KEY}
    try:
        response = requests.get(base_url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        if data['status'] == '1' and data['result'][0]['ABI'] != 'Contract source code not verified':
            return {
                "name": data['result'][0]['ContractName'],
                "abi": json.loads(data['result'][0]['ABI']),
                "verified": True
            }
        else:
            return {"name": "Not Verified", "abi": None, "verified": False}
    except requests.exceptions.RequestException:
        return {"name": "API Error", "abi": None, "verified": False}

def extract_events_from_abi(abi):
    """Parses an ABI to get event signatures."""
    if not abi: return ""
    events = [f"{item['name']}({', '.join([f'{inp['type']} {inp['name']}' for inp in item.get('inputs', [])])})"
              for item in abi if item.get('type') == 'event']
    return ", ".join(events)

def main():
    """Main function uses a ThreadPoolExecutor and a tqdm progress bar."""
    if not os.path.exists(INPUT_FILE):
        print(f"🔥 Error: Input file '{INPUT_FILE}' not found.")
        return

    df = pd.read_csv(INPUT_FILE)
    
    df.rename(columns={'contract_address': 'address'}, inplace=True)
    
    contracts_to_process = df.to_dict('records')
    total_contracts = len(contracts_to_process)
    final_dataset = []

    print(f"🚀 Starting to process {total_contracts} contracts with {MAX_WORKERS} workers...")

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        future_to_contract = {executor.submit(get_contract_details, info): info for info in contracts_to_process}
        
        for future in tqdm(as_completed(future_to_contract), total=total_contracts, desc="Fetching ABIs"):
            contract_info = future_to_contract[future]
            details = future.result()
            
            event_string = "—"
            if details['verified']:
                event_string = extract_events_from_abi(details['abi'])

            final_dataset.append({
                "protocol": contract_info['protocol'],
                "network": contract_info['network'],
                "contract_address": contract_info['address'],
                "contract_name": details['name'],
                "verified": "yes" if details['verified'] else "no",
                "events": event_string
            })

    print("\n🏁 Process finished.")
    with open(OUTPUT_FILE, 'w') as f:
        json.dump(final_dataset, f, indent=2)

    print(f"🎉 Success! Processed all contracts and saved the final dataset to '{OUTPUT_FILE}'.")

if __name__ == "__main__":
    main()