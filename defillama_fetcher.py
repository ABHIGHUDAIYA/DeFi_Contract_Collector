import pandas as pd
import requests
import time
import os
from concurrent.futures import ThreadPoolExecutor, as_completed

# --- Configuration ---
INPUT_FILE = 'protocols.csv'
OUTPUT_FILE = 'contracts_found_by_api.csv'
ALL_PROTOCOLS_ENDPOINT = "https://api.llama.fi/protocols"
PROTOCOL_ENDPOINT = "https://api.llama.fi/protocol/{slug}"
MAX_WORKERS = 20
REQUEST_TIMEOUT = 30 # Timeout in seconds for each request

def get_master_protocol_list():
    """Fetches the complete list of protocols from DeFiLlama."""
    try:
        print("Fetching master protocol list from DeFiLlama...")
        response = requests.get(ALL_PROTOCOLS_ENDPOINT, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        protocols = response.json()
        return {p['name'].lower(): p['slug'] for p in protocols}
    except requests.exceptions.RequestException as e:
        print(f"❌ Critical Error: Could not fetch master protocol list: {e}")
        return None

def get_contracts_for_protocol(protocol_info):
    """Queries the DeFiLlama API for a specific protocol."""
    protocol_slug = protocol_info['slug']
    protocol_name_original = protocol_info['original_name']
    
    try:
        url = PROTOCOL_ENDPOINT.format(slug=protocol_slug)
        response = requests.get(url, timeout=REQUEST_TIMEOUT)

        if response.status_code in [400, 404]:
            return []
        response.raise_for_status()
        data = response.json()
        
        found_contracts = []
        if 'chainTvls' in data:
            for chain, tvl_data in data['chainTvls'].items():
                if isinstance(tvl_data, dict) and 'tokens' in tvl_data:
                    for token in tvl_data['tokens']:
                        if 'address' in token and token['address'] and token['address'].startswith('0x'):
                            found_contracts.append({
                                'protocol': protocol_name_original,
                                'network': chain.lower(),
                                'contract_address': token['address']
                            })
        if 'address' in data and data['address'] and data['address'].startswith('0x'):
             chain = data.get('chain', 'unknown')
             found_contracts.append({
                 'protocol': protocol_name_original,
                 'network': chain.lower(),
                 'contract_address': data['address']
             })
        return found_contracts
    except requests.exceptions.RequestException:
        return []

def main():
    """Main function now uses a ThreadPoolExecutor for concurrency."""
    if not os.path.exists(INPUT_FILE):
        print(f"🔥 Error: Input file '{INPUT_FILE}' not found.")
        return

    master_list = get_master_protocol_list()
    if not master_list:
        return

    df = pd.read_csv(INPUT_FILE)
    if 'protocol' not in df.columns:
        print(f"🔥 Error: Input file must have a 'protocol' column.")
        return

    all_contracts = []
    protocols_to_query = []
    
    print("\nMatching your protocols against the master list...")
    for index, row in df.iterrows():
        protocol_name_from_csv = row['protocol']
        normalized_name = protocol_name_from_csv.lower().replace("_", " ")
        protocol_slug = master_list.get(normalized_name)
        
        if protocol_slug:
            protocols_to_query.append({'slug': protocol_slug, 'original_name': protocol_name_from_csv})

    total_to_query = len(protocols_to_query)
    print(f"Found {total_to_query} matching protocols to query.")
    
    print(f"🚀 Starting to fetch data with {MAX_WORKERS} workers...")
    
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = [executor.submit(get_contracts_for_protocol, proto_info) for proto_info in protocols_to_query]
        
        processed_count = 0
        for future in as_completed(futures):
            contracts = future.result()
            if contracts:
                all_contracts.extend(contracts)
            
            processed_count += 1
            print(f"  Processed {processed_count}/{total_to_query} protocols...", end='\r')

    print("\n\n🏁 Process finished.")

    if not all_contracts:
        print("No contracts were found via the API.")
        return
        
    output_df = pd.DataFrame(all_contracts).drop_duplicates()
    output_df.to_csv(OUTPUT_FILE, index=False)
    
    print(f"🎉 Success! Found {len(output_df)} unique contracts and saved them to '{OUTPUT_FILE}'.")

if __name__ == "__main__":
    main()