#!/usr/bin/env python3
"""
Unit tests for Ethereum Transaction Fetcher
"""

import unittest
from unittest.mock import patch, MagicMock
import tempfile
import os
import csv
from eth_transaction_fetcher import EthTransactionFetcher

class TestEthTransactionFetcher(unittest.TestCase):
    
    def setUp(self):
        self.fetcher = EthTransactionFetcher(api_key="test_key")
    
    def test_process_normal_transaction(self):
        """Test normal ETH transaction processing"""
        mock_tx = {
            'hash': '0x123abc',
            'timeStamp': '1640995200',
            'from': '0xabc123',
            'to': '0xdef456',
            'value': '1000000000000000000',  # 1 ETH
            'gasUsed': '21000',
            'gasPrice': '20000000000'
        }
        
        result = self.fetcher.process_normal_transaction(mock_tx)
        
        self.assertEqual(result['transaction_hash'], '0x123abc')
        self.assertEqual(result['transaction_type'], 'ETH Transfer')
        self.assertEqual(result['asset_symbol'], 'ETH')
        self.assertEqual(result['value_amount'], 1.0)
        self.assertEqual(result['gas_fee_eth'], 0.00042)
    
    def test_process_erc20_transaction(self):
        """Test ERC-20 token transaction processing"""
        mock_tx = {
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
        
        result = self.fetcher.process_erc20_transaction(mock_tx)
        
        self.assertEqual(result['transaction_type'], 'ERC-20')
        self.assertEqual(result['asset_symbol'], 'USDC')
        self.assertEqual(result['value_amount'], 1.0)
        self.assertEqual(result['asset_contract_address'], '0xa0b86a33e6776e681c6d906b051b61c62c0c1b2a')
    
    def test_process_erc721_transaction(self):
        """Test ERC-721 NFT transaction processing"""
        mock_tx = {
            'hash': '0x789ghi',
            'timeStamp': '1640995200',
            'from': '0xabc123',
            'to': '0xdef456',
            'contractAddress': '0xbc4ca0eda7647a8ab7c2061c2e118a18a936f13d',
            'tokenName': 'BoredApeYachtClub',
            'tokenID': '1234',
            'gasUsed': '85000',
            'gasPrice': '30000000000'
        }
        
        result = self.fetcher.process_erc721_transaction(mock_tx)
        
        self.assertEqual(result['transaction_type'], 'ERC-721')
        self.assertEqual(result['asset_symbol'], 'BoredApeYachtClub')
        self.assertEqual(result['token_id'], '1234')
        self.assertEqual(result['value_amount'], 1)
    
    @patch('requests.get')
    def test_fetch_normal_transactions_success(self, mock_get):
        """Test successful API call for normal transactions"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'status': '1',
            'result': [{'hash': '0x123', 'timeStamp': '1640995200'}]
        }
        mock_get.return_value = mock_response
        
        result = self.fetcher.fetch_normal_transactions('0xtest')
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['hash'], '0x123')
    
    @patch('requests.get')
    def test_fetch_normal_transactions_api_error(self, mock_get):
        """Test API error handling"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'status': '0',
            'message': 'NOTOK'
        }
        mock_get.return_value = mock_response
        
        result = self.fetcher.fetch_normal_transactions('0xtest')
        
        self.assertEqual(result, [])
    
    def test_export_to_csv(self):
        """Test CSV export functionality"""
        transactions = [
            {
                'transaction_hash': '0x123',
                'datetime': '2022-01-01T00:00:00',
                'from_address': '0xabc',
                'to_address': '0xdef',
                'transaction_type': 'ETH Transfer',
                'asset_contract_address': '',
                'asset_symbol': 'ETH',
                'token_id': '',
                'value_amount': 1.0,
                'gas_fee_eth': 0.001
            }
        ]
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
            temp_filename = f.name
        
        try:
            self.fetcher.export_to_csv(transactions, temp_filename)
            
            # Verify CSV content
            with open(temp_filename, 'r') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]['transaction_hash'], '0x123')
            self.assertEqual(rows[0]['asset_symbol'], 'ETH')
            
        finally:
            os.unlink(temp_filename)
    
    def test_export_empty_transactions(self):
        """Test CSV export with empty transaction list"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
            temp_filename = f.name
        
        try:
            self.fetcher.export_to_csv([], temp_filename)
            # Should not create file for empty transactions
            
        finally:
            if os.path.exists(temp_filename):
                os.unlink(temp_filename)

if __name__ == '__main__':
    unittest.main()
