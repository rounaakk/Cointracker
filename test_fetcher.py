#!/usr/bin/env python3
"""
Test script for Ethereum Transaction Fetcher
"""

from eth_transaction_fetcher import EthTransactionFetcher
from datetime import datetime

def test_processing():
    """Test transaction processing with mock data"""
    fetcher = EthTransactionFetcher()
    
    # Mock normal transaction
    mock_normal_tx = {
        'hash': '0x123abc',
        'timeStamp': '1640995200',  # 2022-01-01
        'from': '0xabc123',
        'to': '0xdef456',
        'value': '1000000000000000000',  # 1 ETH
        'gasUsed': '21000',
        'gasPrice': '20000000000'  # 20 Gwei
    }
    
    # Mock ERC-20 transaction
    mock_erc20_tx = {
        'hash': '0x456def',
        'timeStamp': '1640995200',
        'from': '0xabc123',
        'to': '0xdef456',
        'contractAddress': '0xa0b86a33e6776e681c6d906b051b61c62c0c1b2a',
        'tokenSymbol': 'USDC',
        'tokenDecimal': '6',
        'value': '1000000',  # 1 USDC
        'gasUsed': '65000',
        'gasPrice': '20000000000'
    }
    
    # Test processing
    processed_normal = fetcher.process_normal_transaction(mock_normal_tx)
    processed_erc20 = fetcher.process_erc20_transaction(mock_erc20_tx)
    
    print("Normal Transaction Processing:")
    print(f"  Hash: {processed_normal['transaction_hash']}")
    print(f"  Type: {processed_normal['transaction_type']}")
    print(f"  Value: {processed_normal['value_amount']} ETH")
    print(f"  Gas Fee: {processed_normal['gas_fee_eth']} ETH")
    
    print("\nERC-20 Transaction Processing:")
    print(f"  Hash: {processed_erc20['transaction_hash']}")
    print(f"  Type: {processed_erc20['transaction_type']}")
    print(f"  Symbol: {processed_erc20['asset_symbol']}")
    print(f"  Value: {processed_erc20['value_amount']} USDC")
    
    # Test CSV export
    transactions = [processed_normal, processed_erc20]
    fetcher.export_to_csv(transactions, "test_output.csv")
    
    print("\nTest completed successfully!")

if __name__ == "__main__":
    test_processing()
