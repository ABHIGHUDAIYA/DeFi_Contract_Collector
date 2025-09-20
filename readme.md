# 🪙 DeFi Protocol Contract & Event Collector

This project provides a complete data pipeline for collecting smart contract addresses and their corresponding event signatures for a large number of DeFi protocols across multiple EVM-compatible blockchains.

## 🎯 Project Goal

The primary objective is to build a comprehensive and structured dataset that maps DeFi protocols to their on-chain smart contracts and the events those contracts emit. This work focuses on the challenges of **data collection and structuring**, not smart contract development.

-----

## ⚙️ Workflow Overview

The data collection was performed using a systematic, multi-phased approach to ensure the final dataset was both broad and detailed.

### Phase 1: Address Collection

To begin the project, a multithreaded Python script was developed to systematically collect contract addresses from the public DeFiLlama API.

The script initiated by fetching a master list of all protocols recognized by DeFiLlama, creating an accurate mapping between the names in the provided dataset and their corresponding API identifiers. It then processed the initial list of over 12,000 protocols, querying the API for each matched entry to extract all available smart contract addresses across their supported blockchains.

This API-first strategy successfully built the foundational dataset, yielding hundreds of unique contract addresses that formed the basis for the subsequent phases of the project.

### Phases 2 & 3: ABI Fetching & Event Extraction

A second, more sophisticated Python script was developed to process the list of collected contract addresses. This script uses a multithreaded approach with a visual progress bar to:

1.  Connect to the appropriate block explorer API (e.g., Etherscan, Polygonscan) for each contract's network.
2.  Check if the contract source code is **verified**.
3.  If verified, download the contract's **ABI** (Application Binary Interface).
4.  Parse the ABI to extract only the `event` signatures, formatting them into a human-readable string.
5.  Consolidate all collected data into a final, structured JSON file.

-----

## 🛠️ Tech Stack & Tools

  * **Programming Language**: Python 3
  * **Core Libraries**:
      * `pandas` for data handling and CSV manipulation.
      * `requests` for making robust API calls.
      * `concurrent.futures` for multithreading to accelerate network requests.
      * `tqdm` for creating an informative visual progress bar.
  * **Data Sources**:
      * **DeFiLlama API**: For the initial bulk collection of protocol names and contract addresses.
      * **Block Explorer APIs** (Etherscan, Polygonscan, etc.): For fetching contract ABIs and verification status.

-----

## 🗂️ Final Folder Structure

The final project is organized into a clean and understandable structure:

```
/DeFi-Contract-Collector
├── README.md                 # This project explanation file
├── defillama_fetcher.py      # Script for Phase 1 (Address Collection)
├── abi_fetcher.py            # Script for Phases 2 & 3 (ABI & Event Fetching)
├── protocols.csv             # The initial raw input list of protocols
├── contracts_found_by_api.csv # Intermediate data - output from the first script
└── final_protocol_dataset.json # The final JSON output of the project
```

-----

## 📊 Final Dataset Structure

The final output is a single JSON file (`final_protocol_dataset.json`) containing a list of contract objects. Each object has the following structure:

```json
[
  {
    "protocol": "gate",
    "network": "ethereum",
    "contract_address": "0xe66747a101bff2dba3697199dcce5b743b454759",
    "contract_name": "GateChainToken",
    "verified": "yes",
    "events": "Active(address msgSender), Reset(address msgSender), Burn(address from, uint256 value), Freeze(address from, uint256 value), Unfreeze(address from, uint256 value), Transfer(address from, address to, uint256 value), Approval(address tokenOwner, address spender, uint256 value)"
  },
  {
    "protocol": "stargate_v2",
    "network": "ethereum",
    "contract_address": "0xaf5191b0de278c7286d6c7cc6ab6bb8a73ba2cd6",
    "contract_name": "Not Verified",
    "verified": "no",
    "events": "—"
  }
]
```

-----

## 🚀 How to Replicate

1.  **Clone the Repository.**
2.  **Install Dependencies**:
    ```bash
    pip install pandas requests tqdm
    ```
3.  **Prepare Input**: Ensure you have a `protocols.csv` file with a `protocol` column in the root directory.
4.  **Run Phase 1 Script**: Execute `defillama_fetcher.py` to generate the `contracts_found_by_api.csv` file.
5.  **Add API Key**: Open `abi_fetcher.py` and add your Etherscan (or equivalent) API key to the `API_KEY` variable.
6.  **Run Phase 2/3 Script**: Execute `abi_fetcher.py` to generate the final `final_protocol_dataset.json`.

-----

### 📌 Notes
* 🚀 High-Speed Processing: Multithreaded scripts query thousands of protocols concurrently, drastically reducing data collection time.

* 🎯 Strategic Data Fetching: Employs a two-phase strategy, first using the DeFiLlama API for broad discovery, then block explorer APIs for detailed data.

* 🛡️ Resilient & Robust: Gracefully handles errors like unverified contracts or unsupported networks, ensuring a complete and uninterrupted run.

* 🔧 Easily Configurable: Key parameters like API keys and worker counts are located at the top of each script for easy modification.

-----

## 👨‍💻 Author

**Abhi Ghudaiya**

B.Tech CSE (Artificial Intelligence Specialization)

