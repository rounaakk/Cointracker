#!/usr/bin/env python3
"""
Script to run the fetcher with your own API key
Get a free API key from: https://etherscan.io/apis
"""

from eth_transaction_fetcher import EthTransactionFetcher
import sys

def main():
    if len(sys.argv) < 2:
        print("Usage: python run_with_api_key.py <ethereum_address> [api_key]")
        print("Get free API key from: https://etherscan.io/apis")
        sys.exit(1)
    
    address = sys.argv[1].lower()
    api_key = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not api_key:
        print("Warning: No API key provided. Using default (may hit rate limits)")
        print("Usage: python run_with_api_key.py <address> <api_key>")
    
    fetcher = EthTransactionFetcher(api_key=api_key)
    
    try:
        transactions = fetcher.fetch_all_transactions(address)
        
        if transactions:
            filename = f"eth_transactions_{address[:8]}.csv"
            fetcher.export_to_csv(transactions, filename)
        else:
            print("\nNo Transactions found")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
