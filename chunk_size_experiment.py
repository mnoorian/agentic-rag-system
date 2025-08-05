#!/usr/bin/env python3
"""
Chunk Size Experimentation Tool

This script allows you to experiment with different chunk sizes and compare their impact
on document processing, storage, and search accuracy.

Usage:
    python chunk_size_experiment.py
"""

import asyncio
import sys
import time
from pathlib import Path
import requests
import json
from typing import Dict, List, Any

# Add the backend directory to the Python path
sys.path.append(str(Path(__file__).parent / "backend"))

from backend.core.data_processing_pipeline.simple_embeddings_indexer import SimpleEmbeddingsIndexer
from backend.app.config import settings


class ChunkSizeExperimenter:
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.test_results = []
        
    def log(self, message, level="INFO"):
        """Log a message with timestamp"""
        timestamp = time.strftime("%H:%M:%S")
        print(f"[{timestamp}] {level}: {message}")
        
    async def test_chunk_size(self, chunk_size: int, chunk_overlap: int = None) -> Dict[str, Any]:
        """Test a specific chunk size configuration."""
        if chunk_overlap is None:
            chunk_overlap = max(50, chunk_size // 5)  # 20% overlap, minimum 50 chars
            
        self.log(f"Testing chunk_size={chunk_size}, chunk_overlap={chunk_overlap}")
        
        # Create test document
        test_content = self.create_test_document()
        test_file_path = Path(f"test_chunk_{chunk_size}.txt")
        
        with open(test_file_path, "w", encoding="utf-8") as f:
            f.write(test_content)
        
        try:
            # Initialize indexer with specific chunk size
            indexer = SimpleEmbeddingsIndexer(
                weaviate_url=settings.weaviate_url,
                weaviate_api_key=settings.weaviate_api_key,
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap
            )
            
            # Process document
            start_time = time.time()
            collection_name = await indexer.process_and_index_file(
                str(test_file_path), 
                test_file_path.name,
                f"ChunkTest_{chunk_size}"
            )
            processing_time = time.time() - start_time
            
            # Get collection info
            collection_info = await indexer.get_collection_info(collection_name)
            
            # Test search queries
            search_results = await self.test_search_queries(collection_name)
            
            # Clean up test file
            test_file_path.unlink()
            
            return {
                "chunk_size": chunk_size,
                "chunk_overlap": chunk_overlap,
                "collection_name": collection_name,
                "processing_time": processing_time,
                "total_chunks": collection_info["object_count"],
                "avg_chunk_size": len(test_content) / collection_info["object_count"],
                "search_results": search_results
            }
            
        except Exception as e:
            self.log(f"Error testing chunk size {chunk_size}: {e}", "ERROR")
            if test_file_path.exists():
                test_file_path.unlink()
            return {
                "chunk_size": chunk_size,
                "error": str(e)
            }
    
    def create_test_document(self) -> str:
        """Create a comprehensive test document for chunking experiments."""
        return """
# Financial Regulations and Banking Standards

## Introduction to Basel III

The global financial crisis of 2007–2008 exposed significant weaknesses in the regulation and supervision of the banking sector. Poor risk management, excessive leverage, and insufficient liquidity buffers led to the collapse of major financial institutions and prompted governments to deploy massive bailouts to prevent systemic failure.

## Key Components of Basel III

### Capital Requirements

Basel III introduces stricter capital requirements to ensure banks can absorb losses during financial stress. The framework includes:

1. **Common Equity Tier 1 (CET1)**: The highest quality of capital, consisting of common shares and retained earnings. Basel III increases the minimum CET1 requirement to 4.5% of risk-weighted assets (RWAs), up from 2% under Basel II.

2. **Tier 1 Capital**: Includes CET1 and other instruments like non-cumulative preferred stock.

3. **Total Capital Requirement**: Basel III sets a minimum total capital ratio of 8%, which includes Tier 1 and Tier 2 capital.

### Liquidity Standards

The framework introduces two key liquidity ratios:

1. **Liquidity Coverage Ratio (LCR)**: Ensures banks can survive short-term liquidity stress by holding sufficient high-quality liquid assets (HQLA) to cover net cash outflows over a 30-day stress period.

2. **Net Stable Funding Ratio (NSFR)**: Promotes stable funding over a one-year horizon, reducing reliance on volatile short-term borrowing.

### Leverage Ratio

The leverage ratio is a non-risk-based backstop designed to prevent excessive borrowing. Basel III requires a minimum leverage ratio of 3%, calculated as Tier 1 capital divided by a bank's total exposure.

## Implementation Timeline

Basel III was designed for gradual implementation between 2013 and 2023, allowing banks and regulators to adjust. The implementation includes:

- Phase 1 (2013-2015): Initial capital requirements
- Phase 2 (2016-2018): Additional capital buffers
- Phase 3 (2019-2023): Final implementation and refinements

## Impact on Banking Sector

The implementation of Basel III has led to:

1. **Stronger Capitalization**: Banks have significantly increased their capital buffers
2. **Improved Risk Management**: Enhanced internal risk management systems
3. **Better Liquidity**: Improved liquidity management practices
4. **Reduced Leverage**: Lower leverage ratios across the banking sector

## Challenges and Criticisms

Despite its benefits, Basel III faces several challenges:

1. **Implementation Complexity**: The framework is highly technical and resource-intensive
2. **Regulatory Arbitrage**: Differences in local interpretation create opportunities for regulatory arbitrage
3. **Reduced Credit Availability**: Stricter requirements may reduce banks' willingness to lend
4. **Cost Burden**: Implementation costs are particularly high for smaller banks

## Future Developments

The Basel Committee continues to refine the framework through:

1. **Basel III Finalization**: Further refinements to the standard
2. **Climate Risk Integration**: Incorporating climate-related financial risks
3. **Digital Asset Considerations**: Addressing risks from digital assets and cryptocurrencies
4. **Cybersecurity Standards**: Enhancing cyber resilience requirements

## Conclusion

Basel III represents a comprehensive response to the financial crisis, significantly strengthening the global banking system. While implementation challenges remain, the framework has successfully improved bank resilience and reduced systemic risk in the financial sector.
"""
    
    async def test_search_queries(self, collection_name: str) -> Dict[str, Any]:
        """Test various search queries to evaluate chunk size impact."""
        test_queries = [
            "What are the capital requirements in Basel III?",
            "How does the leverage ratio work?",
            "What is the implementation timeline?",
            "What are the main criticisms of Basel III?",
            "How does Basel III affect credit availability?"
        ]
        
        results = {}
        for query in test_queries:
            try:
                response = requests.post(
                    f"{self.base_url}/api/database/search/semantic",
                    json={"query": query},
                    timeout=10
                )
                if response.status_code == 200:
                    data = response.json()
                    results[query] = {
                        "results_count": len(data.get("results", [])),
                        "top_result_distance": data.get("results", [{}])[0].get("distance", "N/A") if data.get("results") else "N/A"
                    }
                else:
                    results[query] = {"error": f"HTTP {response.status_code}"}
            except Exception as e:
                results[query] = {"error": str(e)}
        
        return results
    
    async def run_experiment(self, chunk_sizes: List[int] = None):
        """Run experiments with different chunk sizes."""
        if chunk_sizes is None:
            chunk_sizes = [256, 512, 1024, 2048, 4096]
        
        self.log("🧪 Starting Chunk Size Experimentation")
        self.log("=" * 60)
        
        results = []
        for chunk_size in chunk_sizes:
            result = await self.test_chunk_size(chunk_size)
            results.append(result)
            self.log(f"✅ Completed test for chunk_size={chunk_size}")
        
        # Analyze results
        self.analyze_results(results)
        
        # Save results
        with open("chunk_size_experiment_results.json", "w") as f:
            json.dump(results, f, indent=2)
        
        self.log("📊 Results saved to chunk_size_experiment_results.json")
        return results
    
    def analyze_results(self, results: List[Dict[str, Any]]):
        """Analyze and display experiment results."""
        self.log("\n📈 EXPERIMENT RESULTS ANALYSIS")
        self.log("=" * 60)
        
        print(f"{'Chunk Size':<12} {'Chunks':<8} {'Avg Size':<10} {'Time(s)':<8} {'Quality':<10}")
        print("-" * 60)
        
        for result in results:
            if "error" in result:
                print(f"{result['chunk_size']:<12} {'ERROR':<8} {'N/A':<10} {'N/A':<8} {'N/A':<10}")
                continue
                
            # Calculate quality score based on search results
            quality_score = self.calculate_quality_score(result.get("search_results", {}))
            
            print(f"{result['chunk_size']:<12} {result['total_chunks']:<8} "
                  f"{result['avg_chunk_size']:<10.0f} {result['processing_time']:<8.2f} "
                  f"{quality_score:<10.2f}")
        
        # Recommendations
        self.log("\n💡 RECOMMENDATIONS")
        self.log("=" * 60)
        
        valid_results = [r for r in results if "error" not in r]
        if valid_results:
            best_quality = max(valid_results, key=lambda x: self.calculate_quality_score(x.get("search_results", {})))
            fastest = min(valid_results, key=lambda x: x.get("processing_time", float('inf')))
            most_chunks = max(valid_results, key=lambda x: x.get("total_chunks", 0))
            
            self.log(f"🎯 Best Quality: {best_quality['chunk_size']} chars (Quality: {self.calculate_quality_score(best_quality.get('search_results', {})):.2f})")
            self.log(f"⚡ Fastest Processing: {fastest['chunk_size']} chars ({fastest['processing_time']:.2f}s)")
            self.log(f"📊 Most Granular: {most_chunks['chunk_size']} chars ({most_chunks['total_chunks']} chunks)")
    
    def calculate_quality_score(self, search_results: Dict[str, Any]) -> float:
        """Calculate a quality score based on search results."""
        if not search_results:
            return 0.0
        
        total_score = 0
        valid_queries = 0
        
        for query, result in search_results.items():
            if "error" in result:
                continue
                
            valid_queries += 1
            results_count = result.get("results_count", 0)
            distance = result.get("top_result_distance", 1.0)
            
            # Score based on number of results and distance (lower distance = better)
            if isinstance(distance, (int, float)):
                distance_score = max(0, 1 - distance)  # Convert distance to 0-1 score
            else:
                distance_score = 0.5
            
            query_score = (results_count * 0.3) + (distance_score * 0.7)
            total_score += query_score
        
        return total_score / valid_queries if valid_queries > 0 else 0.0


async def main():
    """Main function to run the chunk size experiment."""
    experimenter = ChunkSizeExperimenter()
    
    # Test different chunk sizes
    chunk_sizes = [256, 512, 1024, 2048, 4096]
    
    try:
        results = await experimenter.run_experiment(chunk_sizes)
        
        print("\n🎉 Experiment completed successfully!")
        print("📁 Check 'chunk_size_experiment_results.json' for detailed results")
        
    except Exception as e:
        print(f"❌ Experiment failed: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code) 