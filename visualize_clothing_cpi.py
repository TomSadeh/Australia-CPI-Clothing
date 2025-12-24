#!/usr/bin/env python3
"""
Visualize Australia CPI - Clothing and Footwear
This script reads the ABS CPI data and creates a visualization of clothing and footwear prices over time.
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
from pathlib import Path

def load_and_process_data(file_path):
    """Load and process the CPI data from the Excel file."""
    # Read the Data1 sheet without headers
    df = pd.read_excel(file_path, sheet_name='Data1', header=None)
    
    # Extract dates (column 0, starting from row 10)
    dates = df.iloc[10:, 0].values
    
    # Extract Clothing and footwear index (column 3, starting from row 10)
    clothing_index = df.iloc[10:, 3].values
    
    # Create a DataFrame
    data = pd.DataFrame({
        'Date': pd.to_datetime(dates),
        'Clothing_Footwear_Index': pd.to_numeric(clothing_index, errors='coerce')
    })
    
    # Remove any rows with NaN values
    data = data.dropna()
    
    # Sort by date
    data = data.sort_values('Date')
    
    return data

def create_visualization(data, start_year=2000, normalize=True):
    """Create a line chart visualization of the clothing CPI data.
    
    Args:
        data: DataFrame with Date and Clothing_Footwear_Index columns
        start_year: Starting year for the visualization
        normalize: If True, normalize so start year = 100
    """
    # Filter data from start_year onwards
    data_filtered = data[data['Date'] >= pd.Timestamp(f'{start_year}-01-01')].copy()
    
    # Normalize to base 100 at start year if requested
    if normalize:
        base_value = data_filtered['Clothing_Footwear_Index'].iloc[0]
        data_filtered['Normalized_Index'] = (data_filtered['Clothing_Footwear_Index'] / base_value) * 100
        plot_column = 'Normalized_Index'
        ylabel = f'Index (Base: {start_year} = 100)'
    else:
        plot_column = 'Clothing_Footwear_Index'
        ylabel = 'Index Number'
    
    # Create figure with high resolution
    plt.figure(figsize=(14, 8))
    
    # Plot the data
    plt.plot(data_filtered['Date'], data_filtered[plot_column], 
             linewidth=2, color='#2E86AB', marker='o', markersize=3, 
             label='Clothing & Footwear CPI')
    
    # Customize the plot
    title_suffix = f' (Normalized: {start_year}=100)' if normalize else ''
    plt.title('Australia CPI: Clothing and Footwear Index' + title_suffix + '\n' + 
              f'Quarterly Data from {start_year} to {data_filtered["Date"].max().year}',
              fontsize=16, fontweight='bold', pad=20)
    
    plt.xlabel('Year', fontsize=13, fontweight='bold')
    plt.ylabel(ylabel, fontsize=13, fontweight='bold')
    
    # Format x-axis to show years nicely
    ax = plt.gca()
    ax.xaxis.set_major_locator(mdates.YearLocator(2))  # Major tick every 2 years
    ax.xaxis.set_minor_locator(mdates.YearLocator(1))  # Minor tick every year
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    
    # Rotate date labels
    plt.xticks(rotation=45, ha='right')
    
    # Add grid
    plt.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)
    
    # Add legend
    plt.legend(fontsize=11, loc='upper left')
    
    # Add data source annotation
    plt.text(0.99, 0.01, 'Source: Australian Bureau of Statistics (ABS)', 
             transform=ax.transAxes, fontsize=9, 
             verticalalignment='bottom', horizontalalignment='right',
             style='italic', alpha=0.7)
    
    # Add statistical info
    start_value = data_filtered[plot_column].iloc[0]
    end_value = data_filtered[plot_column].iloc[-1]
    total_change = ((end_value - start_value) / start_value) * 100
    
    stats_text = f'Total Change: {total_change:.1f}%\n'
    stats_text += f'Start ({data_filtered["Date"].min().strftime("%b %Y")}): {start_value:.1f}\n'
    stats_text += f'End ({data_filtered["Date"].max().strftime("%b %Y")}): {end_value:.1f}'
    
    plt.text(0.02, 0.98, stats_text, 
             transform=ax.transAxes, fontsize=10,
             verticalalignment='top', horizontalalignment='left',
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    # Set y-axis limits based on normalization
    if normalize:
        min_val = data_filtered[plot_column].min()
        max_val = data_filtered[plot_column].max()
        padding = (max_val - min_val) * 0.1
        plt.ylim(bottom=min_val - padding, top=max_val + padding)
        # Add a reference line at 100
        plt.axhline(y=100, color='gray', linestyle='--', linewidth=1, alpha=0.7, label='Base (100)')
        plt.legend(fontsize=11, loc='upper left')
    else:
        plt.ylim(bottom=80, top=120)

    # Tight layout
    plt.tight_layout()
    
    return plt

def main():
    """Main function to run the visualization."""
    # File path
    file_path = Path('.')
    file_name = '640102.xlsx'
    
    print("Loading CPI data...")
    data = load_and_process_data(file_path / file_name)
    
    print(f"Data loaded: {len(data)} observations")
    print(f"Date range: {data['Date'].min().strftime('%Y-%m-%d')} to {data['Date'].max().strftime('%Y-%m-%d')}")
    
    # Create visualization
    print("Creating visualization...")
    plt = create_visualization(data, start_year=2011, normalize=True)
    
    # Save the plot
    output_path = 'clothing_footwear_cpi_chart.png'
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"Chart saved to: {output_path}")
    
    # Also create a chart with full historical data
    print("\nCreating full historical chart...")
    plt2 = create_visualization(data, start_year=data['Date'].min().year, normalize=True)
    output_path2 = 'clothing_footwear_cpi_full_history.png'
    plt2.savefig(output_path2, dpi=300, bbox_inches='tight')
    print(f"Full history chart saved to: {output_path2}")
    
    # Print summary statistics
    print("\n" + "="*60)
    print("SUMMARY STATISTICS")
    print("="*60)
    
    # For data from 2000 onwards
    data_2000 = data[data['Date'] >= pd.Timestamp('2000-01-01')]
    print(f"\nPeriod: 2000 to {data_2000['Date'].max().year}")
    print(f"Starting Index (2000): {data_2000['Clothing_Footwear_Index'].iloc[0]:.2f}")
    print(f"Ending Index ({data_2000['Date'].max().strftime('%b %Y')}): {data_2000['Clothing_Footwear_Index'].iloc[-1]:.2f}")
    print(f"Total Change: {((data_2000['Clothing_Footwear_Index'].iloc[-1] - data_2000['Clothing_Footwear_Index'].iloc[0]) / data_2000['Clothing_Footwear_Index'].iloc[0] * 100):.2f}%")
    print(f"Highest Index: {data_2000['Clothing_Footwear_Index'].max():.2f} ({data_2000.loc[data_2000['Clothing_Footwear_Index'].idxmax(), 'Date'].strftime('%b %Y')})")
    print(f"Lowest Index: {data_2000['Clothing_Footwear_Index'].min():.2f} ({data_2000.loc[data_2000['Clothing_Footwear_Index'].idxmin(), 'Date'].strftime('%b %Y')})")
    
    print("\n✓ Visualization complete!")

if __name__ == '__main__':
    main()
