"""
Grid Convergence Analysis Tools
Implements Richardson extrapolation and Grid Convergence Index (GCI)
"""

import numpy as np


class GridConvergenceAnalyzer:
    """
    Analyze grid convergence using Richardson extrapolation and GCI
    """

    def __init__(self):
        """Initialize analyzer"""
        self.results = {}

    def add_result(self, grid_name, grid_spacing, quantity_dict):
        """
        Add simulation result for a specific grid

        Parameters:
            grid_name: Name identifier (e.g., "80x32", "120x48")
            grid_spacing: Characteristic grid spacing (e.g., dx or sqrt(dx*dy))
            quantity_dict: Dictionary of quantities {name: value}
        """
        self.results[grid_name] = {
            'h': grid_spacing,
            'quantities': quantity_dict
        }

    def compute_richardson_extrapolation(self, quantity_name, grid_names=None):
        """
        Compute Richardson extrapolation for a quantity

        Uses three grids: coarse, medium, fine

        Parameters:
            quantity_name: Name of the quantity to analyze
            grid_names: List of 3 grid names [coarse, medium, fine]
                       If None, uses all available grids sorted by spacing

        Returns:
            dict with keys:
                - 'apparent_order': Apparent order of accuracy p
                - 'extrapolated_value': Richardson extrapolated value
                - 'fine_value': Value on finest grid
                - 'error_estimate': Estimated error on finest grid
                - 'refinement_ratio': Grid refinement ratio r
        """
        if grid_names is None:
            # Sort grids by spacing (coarse to fine)
            sorted_grids = sorted(self.results.items(), key=lambda x: x[1]['h'], reverse=True)
            if len(sorted_grids) < 3:
                raise ValueError("Need at least 3 grids for Richardson extrapolation")
            grid_names = [g[0] for g in sorted_grids[:3]]

        if len(grid_names) != 3:
            raise ValueError("Richardson extrapolation requires exactly 3 grids")

        # Extract values
        coarse_name, medium_name, fine_name = grid_names

        h_coarse = self.results[coarse_name]['h']
        h_medium = self.results[medium_name]['h']
        h_fine = self.results[fine_name]['h']

        f_coarse = self.results[coarse_name]['quantities'][quantity_name]
        f_medium = self.results[medium_name]['quantities'][quantity_name]
        f_fine = self.results[fine_name]['quantities'][quantity_name]

        # Compute refinement ratios
        r21 = h_coarse / h_medium  # Coarse to medium
        r32 = h_medium / h_fine    # Medium to fine

        # Check if refinement ratios are similar
        if abs(r21 - r32) / r21 > 0.1:
            print(f"Warning: Refinement ratios differ significantly: r21={r21:.3f}, r32={r32:.3f}")

        r = r32  # Use medium-to-fine ratio

        # Compute apparent order of accuracy
        epsilon_32 = f_fine - f_medium
        epsilon_21 = f_medium - f_coarse

        if abs(epsilon_21) < 1e-12 or abs(epsilon_32) < 1e-12:
            print(f"Warning: Very small differences detected for {quantity_name}")
            p = np.nan
        else:
            p = np.log(abs(epsilon_21 / epsilon_32)) / np.log(r)

        # Richardson extrapolation
        if not np.isnan(p) and abs(r**p - 1) > 1e-10:
            f_exact = f_fine + (f_fine - f_medium) / (r**p - 1)
            error_estimate = abs(f_fine - f_exact)
        else:
            f_exact = f_fine
            error_estimate = abs(epsilon_32)

        return {
            'apparent_order': p,
            'extrapolated_value': f_exact,
            'fine_value': f_fine,
            'medium_value': f_medium,
            'coarse_value': f_coarse,
            'error_estimate': error_estimate,
            'refinement_ratio': r,
            'grid_names': grid_names
        }

    def compute_gci(self, quantity_name, grid_names=None, safety_factor=1.25):
        """
        Compute Grid Convergence Index (GCI)

        Parameters:
            quantity_name: Name of the quantity to analyze
            grid_names: List of 3 grid names [coarse, medium, fine]
            safety_factor: Safety factor (default 1.25 for 3+ grids)

        Returns:
            dict with keys:
                - 'GCI_fine': GCI for fine grid (%)
                - 'GCI_medium': GCI for medium grid (%)
                - 'asymptotic_ratio': Ratio to check asymptotic range
                - 'in_asymptotic_range': Boolean, True if ratio ≈ 1
        """
        richardson = self.compute_richardson_extrapolation(quantity_name, grid_names)

        p = richardson['apparent_order']
        r = richardson['refinement_ratio']
        f_fine = richardson['fine_value']
        f_medium = richardson['medium_value']
        f_coarse = richardson['coarse_value']

        if np.isnan(p):
            return {
                'GCI_fine': np.nan,
                'GCI_medium': np.nan,
                'asymptotic_ratio': np.nan,
                'in_asymptotic_range': False
            }

        # GCI for fine grid (comparing fine and medium)
        epsilon_32 = f_fine - f_medium
        if abs(f_fine) > 1e-12:
            GCI_fine = safety_factor * abs(epsilon_32 / f_fine) / (r**p - 1) * 100
        else:
            GCI_fine = np.nan

        # GCI for medium grid (comparing medium and coarse)
        epsilon_21 = f_medium - f_coarse
        if abs(f_medium) > 1e-12:
            GCI_medium = safety_factor * abs(epsilon_21 / f_medium) / (r**p - 1) * 100
        else:
            GCI_medium = np.nan

        # Check if in asymptotic range
        if not np.isnan(GCI_fine) and not np.isnan(GCI_medium) and abs(GCI_fine) > 1e-12:
            asymptotic_ratio = GCI_medium / (r**p * GCI_fine)
            in_asymptotic_range = abs(asymptotic_ratio - 1.0) < 0.05  # Within 5%
        else:
            asymptotic_ratio = np.nan
            in_asymptotic_range = False

        return {
            'GCI_fine': GCI_fine,
            'GCI_medium': GCI_medium,
            'asymptotic_ratio': asymptotic_ratio,
            'in_asymptotic_range': in_asymptotic_range,
            'apparent_order': p,
            'refinement_ratio': r
        }

    def analyze_all_quantities(self, grid_names=None):
        """
        Perform convergence analysis for all quantities

        Parameters:
            grid_names: List of 3 grid names [coarse, medium, fine]

        Returns:
            dict: {quantity_name: {richardson_results, gci_results}}
        """
        if grid_names is None:
            sorted_grids = sorted(self.results.items(), key=lambda x: x[1]['h'], reverse=True)
            if len(sorted_grids) < 3:
                raise ValueError("Need at least 3 grids")
            grid_names = [g[0] for g in sorted_grids[:3]]

        # Get all quantity names from first grid
        first_grid = grid_names[0]
        quantity_names = list(self.results[first_grid]['quantities'].keys())

        analysis_results = {}

        for qty_name in quantity_names:
            try:
                richardson = self.compute_richardson_extrapolation(qty_name, grid_names)
                gci = self.compute_gci(qty_name, grid_names)

                analysis_results[qty_name] = {
                    'richardson': richardson,
                    'gci': gci
                }
            except Exception as e:
                print(f"Warning: Could not analyze {qty_name}: {e}")
                analysis_results[qty_name] = None

        return analysis_results

    def print_summary(self, quantity_name, grid_names=None):
        """
        Print a formatted summary of convergence analysis

        Parameters:
            quantity_name: Name of the quantity
            grid_names: List of 3 grid names
        """
        richardson = self.compute_richardson_extrapolation(quantity_name, grid_names)
        gci = self.compute_gci(quantity_name, grid_names)

        print("=" * 70)
        print(f"Grid Convergence Analysis: {quantity_name}")
        print("=" * 70)
        print(f"\nGrids analyzed: {richardson['grid_names']}")
        print(f"Refinement ratio r: {richardson['refinement_ratio']:.3f}")
        print(f"\nValues on each grid:")
        print(f"  Coarse:  {richardson['coarse_value']:.6f}")
        print(f"  Medium:  {richardson['medium_value']:.6f}")
        print(f"  Fine:    {richardson['fine_value']:.6f}")
        print(f"\nRichardson Extrapolation:")
        print(f"  Apparent order p: {richardson['apparent_order']:.3f}")
        print(f"  Extrapolated value: {richardson['extrapolated_value']:.6f}")
        print(f"  Error estimate on fine grid: {richardson['error_estimate']:.2e}")
        print(f"\nGrid Convergence Index (GCI):")
        print(f"  GCI_fine:   {gci['GCI_fine']:.2f}%")
        print(f"  GCI_medium: {gci['GCI_medium']:.2f}%")
        print(f"  Asymptotic ratio: {gci['asymptotic_ratio']:.4f} (should be ≈ 1.0)")
        print(f"  In asymptotic range: {gci['in_asymptotic_range']}")
        print("\nInterpretation:")
        if gci['GCI_fine'] < 5:
            print("  ✓ Excellent grid convergence (GCI < 5%)")
        elif gci['GCI_fine'] < 10:
            print("  ✓ Good grid convergence (GCI < 10%)")
        elif gci['GCI_fine'] < 20:
            print("  ⚠ Moderate grid convergence (GCI < 20%)")
        else:
            print("  ✗ Poor grid convergence (GCI > 20%), finer grid recommended")
        print("=" * 70)

    def export_to_csv(self, filename, grid_names=None):
        """
        Export convergence analysis results to CSV

        Parameters:
            filename: Output CSV filename
            grid_names: List of 3 grid names
        """
        import csv

        analysis = self.analyze_all_quantities(grid_names)

        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Quantity', 'Coarse', 'Medium', 'Fine', 'Extrapolated',
                           'Apparent_Order', 'GCI_fine(%)', 'GCI_medium(%)',
                           'Asymptotic_Ratio', 'In_Asymptotic_Range'])

            for qty_name, results in analysis.items():
                if results is None:
                    continue

                rich = results['richardson']
                gci_res = results['gci']

                writer.writerow([
                    qty_name,
                    f"{rich['coarse_value']:.6f}",
                    f"{rich['medium_value']:.6f}",
                    f"{rich['fine_value']:.6f}",
                    f"{rich['extrapolated_value']:.6f}",
                    f"{rich['apparent_order']:.3f}",
                    f"{gci_res['GCI_fine']:.2f}",
                    f"{gci_res['GCI_medium']:.2f}",
                    f"{gci_res['asymptotic_ratio']:.4f}",
                    gci_res['in_asymptotic_range']
                ])

        print(f"Convergence analysis exported to: {filename}")


if __name__ == '__main__':
    # Example usage
    analyzer = GridConvergenceAnalyzer()

    # Add results from three grids
    analyzer.add_result("80x32", 0.125, {'C_d': 1.50, 'wake_length': 2.0})
    analyzer.add_result("120x48", 0.0833, {'C_d': 1.45, 'wake_length': 2.2})
    analyzer.add_result("160x64", 0.0625, {'C_d': 1.43, 'wake_length': 2.3})

    # Analyze drag coefficient
    analyzer.print_summary('C_d')
