# Ethereum Transaction History Fetcher

A Python script that retrieves transaction history for Ethereum wallet addresses and exports to CSV format.

## Features

- Fetches all transaction types: Normal ETH transfers, Internal transfers, ERC-20 tokens, ERC-721 NFTs
- Exports structured CSV with essential transaction details
- Handles rate limiting and error recovery
- Minimal dependencies (only `requests`)

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
python run_with_api_key.py <ethereum_address> <api_key>
```

Example:
```bash
python run_with_api_key.py 0xa39b189482f984388a34460636fea9eb181ad1a6 YOUR_API_KEY
```

## Output

CSV file with columns:
- Transaction Hash
- Date & Time
- From/To Addresses
- Transaction Type (ETH Transfer, Internal Transfer, ERC-20, ERC-721)
- Asset Contract Address
- Asset Symbol/Name
- Token ID (for NFTs)
- Value/Amount
- Gas Fee (ETH)

## API Key

The script uses Etherscan API which has rate limits. For best results:

1. Get a free API key from https://etherscan.io/apis
2. Run with API key: `python run_with_api_key.py <address> <your_api_key>`

Without an API key, you may encounter "NOTOK" errors due to rate limiting.

## Design Choices

1. **Minimal Dependencies**: Only uses `requests` to keep the solution lightweight
2. **Modular Design**: Separate methods for each transaction type for maintainability
3. **Error Handling**: Graceful handling of API failures and missing data
4. **Rate Limiting**: Built-in delays to respect API limits
5. **Data Normalization**: Consistent output format across all transaction types

## Bonus Questions

### Large Scale System Design

For a larger scale system, I would:

1. **Database Structure**:
   - Separate tables for different transaction types with common fields
   - Indexed on address, timestamp, and transaction hash
   - Partitioned by date for efficient querying

2. **Caching Layer**:
   - Redis for frequently accessed wallet data
   - Cache transaction counts and recent activity

3. **Queue System**:
   - Background job processing for large wallet imports
   - Priority queues for real-time vs batch processing

### Complex Transaction Handling

For complex DeFi transactions like Uniswap liquidity provision:

**Trade-offs to consider**:

1. **Granularity vs Simplicity**:
   - Break down into atomic operations (token swaps, LP token minting)
   - vs. Single "Add Liquidity" transaction type

2. **Performance vs Accuracy**:
   - Pre-calculate common DeFi patterns
   - vs. Real-time transaction parsing

3. **Storage vs Computation**:
   - Store decoded transaction data
   - vs. Decode on-demand from raw logs

**Recommended approach**: Hybrid system with transaction categorization engine that identifies patterns and stores both raw data and interpreted actions.

## Critical Test Cases

1. **API Failure Scenarios**:
   - Rate limiting responses
   - Invalid addresses
   - Network timeouts

2. **Data Edge Cases**:
   - Zero-value transactions
   - Failed transactions
   - Contracts with unusual token decimals

3. **Large Dataset Handling**:
   - Wallets with 100k+ transactions
   - Memory usage optimization
   - Pagination handling

4. **CSV Export Validation**:
   - Special characters in token names
   - Unicode handling
   - Large numbers formatting
