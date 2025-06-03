#!/usr/bin/env python3
"""
Example: Data Analysis Agent Usage
Demonstrates data processing, analysis, and enhancement capabilities.
"""

import asyncio
import json
from agents import AgentFactory


async def example_basic_analysis():
    """Example: Basic data analysis."""
    print("=== Basic Data Analysis Example ===")
    
    # Create data analysis agent
    agent_wrapper = AgentFactory.create("data_analysis")
    agent = agent_wrapper.agent
    
    # Analyze simple numeric data
    response = await agent._run_agent(
        "analyze this data: [15, 23, 18, 29, 31, 25, 19, 22, 28, 20]",
        {},
        "example_session_1"
    )
    
    print(f"Status: {response['status']}")
    print(f"Response:\n{response['message']}")


async def example_statistical_analysis():
    """Example: Statistical analysis with structured data."""
    print("\n=== Statistical Analysis Example ===")
    
    agent_wrapper = AgentFactory.create("data_analysis")
    agent = agent_wrapper.agent
    
    # Prepare structured data
    sales_data = [
        {"month": "Jan", "sales": 45000, "costs": 32000, "region": "North"},
        {"month": "Feb", "sales": 52000, "costs": 35000, "region": "North"},
        {"month": "Mar", "sales": 48000, "costs": 31000, "region": "North"},
        {"month": "Jan", "sales": 38000, "costs": 28000, "region": "South"},
        {"month": "Feb", "sales": 41000, "costs": 29000, "region": "South"},
        {"month": "Mar", "sales": 43000, "costs": 30000, "region": "South"},
    ]
    
    # Perform statistical analysis
    response = await agent._run_agent(
        "perform statistical analysis on this sales data",
        {"data": sales_data},
        "example_session_2"
    )
    
    print(f"Status: {response['status']}")
    print(f"Analysis Type: {response['data']['analysis']['analysis_type']}")
    print(f"Response:\n{response['message']}")


async def example_product_enhancement():
    """Example: Product data enhancement with keyword generation."""
    print("\n=== Product Data Enhancement Example ===")
    
    agent_wrapper = AgentFactory.create("data_analysis")
    agent = agent_wrapper.agent
    
    # Product data to enhance
    products = [
        {"name": "Blue Running Shoes Size 10", "category": "footwear", "price": 89.99},
        {"name": "Wireless Noise-Canceling Headphones", "category": "electronics", "price": 249.99},
        {"name": "Organic Green Tea 100 bags", "category": "beverages", "price": 12.99},
        {"name": "Stainless Steel Water Bottle 32oz", "category": "accessories", "price": 34.99},
        {"name": "Yoga Mat Extra Thick Non-Slip", "category": "fitness", "price": 45.99}
    ]
    
    # Enhance product data
    response = await agent._run_agent(
        "enhance product data and generate keywords",
        {"data": products},
        "example_session_3"
    )
    
    print(f"Status: {response['status']}")
    if 'total_enhanced' in response['data']:
        print(f"Products enhanced: {response['data']['total_enhanced']}")
        print(f"Enhancements applied: {', '.join(response['data']['enhancements_applied'])}")
        
        if 'keywords' in response['data']:
            print("\nTop Keywords:")
            for keyword, count in list(response['data']['keywords'].items())[:10]:
                print(f"  {keyword}: {count}")


async def example_predictive_analysis():
    """Example: Predictive analysis with time series data."""
    print("\n=== Predictive Analysis Example ===")
    
    agent_wrapper = AgentFactory.create("data_analysis")
    agent = agent_wrapper.agent
    
    # Time series data
    monthly_sales = [
        {"month": 1, "sales": 45000},
        {"month": 2, "sales": 48000},
        {"month": 3, "sales": 52000},
        {"month": 4, "sales": 51000},
        {"month": 5, "sales": 55000},
        {"month": 6, "sales": 58000},
        {"month": 7, "sales": 61000},
        {"month": 8, "sales": 63000},
        {"month": 9, "sales": 65000},
        {"month": 10, "sales": 68000},
        {"month": 11, "sales": 72000},
        {"month": 12, "sales": 75000}
    ]
    
    # Perform predictive analysis
    response = await agent._run_agent(
        "perform predictive analysis on monthly sales data",
        {"data": monthly_sales},
        "example_session_4"
    )
    
    print(f"Status: {response['status']}")
    print(f"Analysis:\n{response['message']}")


async def example_data_quality_check():
    """Example: Data quality and exploratory analysis."""
    print("\n=== Data Quality Check Example ===")
    
    agent_wrapper = AgentFactory.create("data_analysis")
    agent = agent_wrapper.agent
    
    # Data with quality issues
    messy_data = [
        {"id": 1, "name": "Product A", "price": 29.99, "stock": 100},
        {"id": 2, "name": "Product B", "price": None, "stock": 50},
        {"id": 3, "name": "Product C", "price": 45.99, "stock": None},
        {"id": 3, "name": "Product C", "price": 45.99, "stock": None},  # Duplicate
        {"id": 4, "name": "", "price": 15.99, "stock": 200},  # Empty name
        {"id": 5, "name": "Product E", "price": -10.00, "stock": 30},  # Negative price
    ]
    
    # Perform exploratory analysis
    response = await agent._run_agent(
        "perform exploratory analysis and check data quality",
        {"data": messy_data},
        "example_session_5"
    )
    
    print(f"Status: {response['status']}")
    print(f"Data Quality Report:\n{response['message']}")


async def main():
    """Run all examples."""
    await example_basic_analysis()
    await example_statistical_analysis()
    await example_product_enhancement()
    await example_predictive_analysis()
    await example_data_quality_check()


if __name__ == "__main__":
    asyncio.run(main())