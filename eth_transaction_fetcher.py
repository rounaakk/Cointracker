#!/usr/bin/env python3
"""
Ethereum Transaction History Fetcher
Retrieves and exports transaction history for a given Ethereum wallet address.
"""

import requests
import csv
from datetime import datetime
from typing import List, Dict, Optional
import time

class EthTransactionFetcher:
    def __init__(self, api_key: Optional[str] = None):
        self.base_url = "https://api.etherscan.io/v2/api"
        # Free API key - get your own from etherscan.io for better rate limits
        self.api_key = api_key or "YourApiKeyToken"
        
    def fetch_normal_transactions(self, address: str) -> List[Dict]:
        """Fetch external/normal transactions"""
        params = {
            'chainid': 1,
            'module': 'account',
            'action': 'txlist',
            'address': address,
            'startblock': 0,
            'endblock': 99999999,
            'page': 1,
            'offset': 10000,
            'sort': 'desc',
            'apikey': self.api_key
        }
        
        try:
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if data['status'] == '0' and 'rate limit' in data.get('message', '').lower():
                print("Rate limit reached. Please wait or use your own API key.")
                time.sleep(5)
                return []
            
            if data['status'] != '1':
                print(f"API Warning: {data}")
                print(f"API Warning: {data.get('message', 'Unknown error')}")
                return []
                
            return data['result']
        except requests.exceptions.RequestException as e:
            print(f"Network error: {e}")
            return []
    
    def fetch_internal_transactions(self, address: str) -> List[Dict]:
        """Fetch internal transactions"""
        params = {
            'chainid': 1,
            'module': 'account',
            'action': 'txlistinternal',
            'address': address,
            'startblock': 0,
            'endblock': 99999999,
            'page': 1,
            'offset': 10000,
            'sort': 'desc',
            'apikey': self.api_key
        }
        
        try:
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if data['status'] != '1':
                return []
                
            return data['result']
        except requests.exceptions.RequestException:
            return []
    
    def fetch_erc20_transfers(self, address: str) -> List[Dict]:
        """Fetch ERC-20 token transfers"""
        params = {
            'chainid': 1,
            'module': 'account',
            'action': 'tokentx',
            'address': address,
            'startblock': 0,
            'endblock': 99999999,
            'page': 1,
            'offset': 10000,
            'sort': 'desc',
            'apikey': self.api_key
        }
        
        try:
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if data['status'] != '1':
                return []
                
            return data['result']
        except requests.exceptions.RequestException:
            return []
    
    def fetch_erc721_transfers(self, address: str) -> List[Dict]:
        """Fetch ERC-721 NFT transfers"""
        params = {
            'chainid': 1,
            'module': 'account',
            'action': 'tokennfttx',
            'address': address,
            'startblock': 0,
            'endblock': 99999999,
            'page': 1,
            'offset': 10000,
            'sort': 'desc',
            'apikey': self.api_key
        }
        
        try:
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if data['status'] != '1':
                return []
                
            return data['result']
        except requests.exceptions.RequestException:
            return []
    
    def process_normal_transaction(self, tx: Dict) -> Dict:
        """Process normal ETH transaction"""
        gas_fee = int(tx['gasUsed']) * int(tx['gasPrice']) / 10**18
        
        return {
            'transaction_hash': tx['hash'],
            'datetime': datetime.fromtimestamp(int(tx['timeStamp'])).isoformat(),
            'from_address': tx['from'],
            'to_address': tx['to'],
            'transaction_type': 'ETH Transfer',
            'asset_contract_address': '',
            'asset_symbol': 'ETH',
            'token_id': '',
            'value_amount': int(tx['value']) / 10**18,
            'gas_fee_eth': gas_fee
        }
    
    def process_internal_transaction(self, tx: Dict) -> Dict:
        """Process internal transaction"""
        return {
            'transaction_hash': tx['hash'],
            'datetime': datetime.fromtimestamp(int(tx['timeStamp'])).isoformat(),
            'from_address': tx['from'],
            'to_address': tx['to'],
            'transaction_type': 'Internal Transfer',
            'asset_contract_address': '',
            'asset_symbol': 'ETH',
            'token_id': '',
            'value_amount': int(tx['value']) / 10**18,
            'gas_fee_eth': 0  # Internal txs don't have separate gas fees
        }
    
    def process_erc20_transaction(self, tx: Dict) -> Dict:
        """Process ERC-20 token transaction"""
        decimals = int(tx.get('tokenDecimal', 18))
        value = int(tx['value']) / (10 ** decimals)
        
        return {
            'transaction_hash': tx['hash'],
            'datetime': datetime.fromtimestamp(int(tx['timeStamp'])).isoformat(),
            'from_address': tx['from'],
            'to_address': tx['to'],
            'transaction_type': 'ERC-20',
            'asset_contract_address': tx['contractAddress'],
            'asset_symbol': tx['tokenSymbol'],
            'token_id': '',
            'value_amount': value,
            'gas_fee_eth': int(tx['gasUsed']) * int(tx['gasPrice']) / 10**18
        }
    
    def process_erc721_transaction(self, tx: Dict) -> Dict:
        """Process ERC-721 NFT transaction"""
        return {
            'transaction_hash': tx['hash'],
            'datetime': datetime.fromtimestamp(int(tx['timeStamp'])).isoformat(),
            'from_address': tx['from'],
            'to_address': tx['to'],
            'transaction_type': 'ERC-721',
            'asset_contract_address': tx['contractAddress'],
            'asset_symbol': tx['tokenName'],
            'token_id': tx['tokenID'],
            'value_amount': 1,
            'gas_fee_eth': int(tx['gasUsed']) * int(tx['gasPrice']) / 10**18
        }
    
    def fetch_all_transactions(self, address: str) -> List[Dict]:
        """Fetch and process all transaction types"""
        all_transactions = []
        
        print(f"Fetching transactions for {address}...")
        
        # Normal transactions
        try:
            normal_txs = self.fetch_normal_transactions(address)
            for tx in normal_txs:
                all_transactions.append(self.process_normal_transaction(tx))
            print(f"Found {len(normal_txs)} normal transactions")
            time.sleep(0.5)  # Increased delay for rate limiting
        except Exception as e:
            print(f"Error fetching normal transactions: {e}")
        
        # Internal transactions
        try:
            internal_txs = self.fetch_internal_transactions(address)
            for tx in internal_txs:
                all_transactions.append(self.process_internal_transaction(tx))
            print(f"Found {len(internal_txs)} internal transactions")
            time.sleep(0.5)
        except Exception as e:
            print(f"Error fetching internal transactions: {e}")
        
        # ERC-20 transfers
        try:
            erc20_txs = self.fetch_erc20_transfers(address)
            for tx in erc20_txs:
                all_transactions.append(self.process_erc20_transaction(tx))
            print(f"Found {len(erc20_txs)} ERC-20 transfers")
            time.sleep(0.5)
        except Exception as e:
            print(f"Error fetching ERC-20 transfers: {e}")
        
        # ERC-721 transfers
        try:
            erc721_txs = self.fetch_erc721_transfers(address)
            for tx in erc721_txs:
                all_transactions.append(self.process_erc721_transaction(tx))
            print(f"Found {len(erc721_txs)} ERC-721 transfers")
        except Exception as e:
            print(f"Error fetching ERC-721 transfers: {e}")
        
        # Sort by datetime (newest first)
        all_transactions.sort(key=lambda x: x['datetime'], reverse=True)
        
        return all_transactions
    
    def export_to_csv(self, transactions: List[Dict], filename: str):
        """Export transactions to CSV file"""
        if not transactions:
            print("No transactions to export")
            return
        
        fieldnames = [
            'transaction_hash', 'datetime', 'from_address', 'to_address',
            'transaction_type', 'asset_contract_address', 'asset_symbol',
            'token_id', 'value_amount', 'gas_fee_eth'
        ]
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(transactions)
        
        print(f"Exported {len(transactions)} transactions to {filename}")
