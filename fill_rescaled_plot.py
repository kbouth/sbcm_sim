import csv
import matplotlib.pyplot as plt

def read_sbcm_results(file_path):
    """Read the SBCM results from a CSV file."""
    data = {}
    with open(file_path, 'r') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            percentage = int(row['percentage'])
            setpoint = float(row['setpoint_mV'])
            mean = float(row['mean_mV'])

            if percentage not in data:
                data[percentage] = {'setpoints': [], 'means': []}

            data[percentage]['setpoints'].append(setpoint)
            data[percentage]['means'].append(mean)

    return data

def save_rescaled_table(data, output_file):
    """Save the rescaled setpoints to a new CSV file."""
    with open(output_file, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['percentage', 'index', 'rescaled_setpoint_mV', 'mean_mV'])

        for percentage, values in data.items():
            rescaled_setpoints = [sp * (percentage/100) for sp in values['setpoints']]
            for idx, (rescaled, mean) in enumerate(zip(rescaled_setpoints, values['means']), start=1):
                writer.writerow([percentage, idx, rescaled, mean])

def plot_rescaled_setpoints(data, output_plot):
    """Plot rescaled setpoints based on percentage and save the plot."""
    plt.figure(figsize=(12, 8))  # Adjusted size for better visibility

    intersections = []

    for percentage, values in data.items():
        rescaled_setpoints = [sp * (percentage/100) for sp in values['setpoints']]
        plt.plot(values['means'], rescaled_setpoints, marker='o', linestyle='-', label=f'{percentage}% Fill')

        # Find intersection with 1010 mV line using interpolation
        for i in range(len(values['means']) - 1):
            if values['means'][i] <= 1010 <= values['means'][i + 1]:
                # Linear interpolation
                x1, x2 = values['means'][i], values['means'][i + 1]
                y1, y2 = rescaled_setpoints[i], rescaled_setpoints[i + 1]
                rescaled_intersection = y1 + (1010 - x1) * (y2 - y1) / (x2 - x1)
                intersections.append((percentage, rescaled_intersection))
                break

    # Add vertical line at 1010 mV
    plt.axvline(x=1010, color='red', linestyle='--', label='1010mV')

    # Add intersection points text
    if intersections:
        text = "Intersections at 1010mV:\n" + "\n".join(
            f"{percentage}%: {rescaled:.1f}mV" for percentage, rescaled in sorted(intersections)
        )
        plt.text(0.02, 0.98, text, transform=plt.gca().transAxes,
                 verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    plt.xlabel('Filter Output (mV)')
    plt.ylabel('RF Level (mV)')
    plt.title('SBCM Fill Test: Filter Output vs RF Level')
    plt.grid(True)
    plt.legend(loc='upper right')
    plt.tight_layout()
    plt.savefig(output_plot, dpi=200)
    plt.show()

def plot_individual_percentages(data, output_dir):
    """Plot rescaled setpoints for each percentage individually and save the plots."""
    for percentage, values in data.items():
        plt.figure(figsize=(10, 6))
        rescaled_setpoints = [sp * (percentage / 100) for sp in values['setpoints']]
        plt.plot(values['means'], rescaled_setpoints, marker='o', linestyle='-', label=f'{percentage}% Fill')

        # Add vertical line at 1010 mV
        plt.axvline(x=1010, color='red', linestyle='--', label='1010mV')

        # Find intersection with 1010 mV line using interpolation
        intersection_label = f'{percentage}% Fill'
        for i in range(len(values['means']) - 1):
            if values['means'][i] <= 1010 <= values['means'][i + 1]:
                # Linear interpolation
                x1, x2 = values['means'][i], values['means'][i + 1]
                y1, y2 = rescaled_setpoints[i], rescaled_setpoints[i + 1]
                rescaled_intersection = y1 + (1010 - x1) * (y2 - y1) / (x2 - x1)
                intersection_label += f' (Intersection: {rescaled_intersection:.1f}mV)'
                break

        plt.legend([intersection_label, '1010mV'], loc='upper right')

        plt.xlabel('Filter Output (mV)')
        plt.ylabel('RF Level (mV)')
        plt.title(f'SBCM Filter Output vs RF Level ({percentage}% Fill)')
        plt.grid(True)
        plt.tight_layout()

        output_plot = f"{output_dir}/rescaled_plot_{percentage}percent.png"
        plt.savefig(output_plot, dpi=200)
        plt.close()

def plot_rescaled_zoom(data, output_plot):
    """Plot rescaled setpoints based on percentage and save the plot."""
    plt.figure(figsize=(12, 8))  # Adjusted size for better visibility

    intersections = []

    for percentage, values in data.items():
        rescaled_setpoints = [sp * (percentage/100) for sp in values['setpoints']]
        plt.plot(values['means'], rescaled_setpoints, marker='o', linestyle='-', label=f'{percentage}% Fill')

        # Find intersection with 1010 mV line using interpolation
        for i in range(len(values['means']) - 1):
            if values['means'][i] <= 1010 <= values['means'][i + 1]:
                # Linear interpolation
                x1, x2 = values['means'][i], values['means'][i + 1]
                y1, y2 = rescaled_setpoints[i], rescaled_setpoints[i + 1]
                rescaled_intersection = y1 + (1010 - x1) * (y2 - y1) / (x2 - x1)
                intersections.append((percentage, rescaled_intersection))
                break

    # Add vertical line at 1010 mV
    plt.axvline(x=1010, color='red', linestyle='--', label='1010mV')

    # Add intersection points text
    if intersections:
        text = "Intersections at 1010mV:\n" + "\n".join(
            f"{percentage}%: {rescaled:.1f}mV" for percentage, rescaled in sorted(intersections)
        )
        plt.text(0.12, 0.98, text, transform=plt.gca().transAxes,
                 verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    plt.xlabel('Filter Output (mV)')
    plt.ylabel('RF Level (mV)')
    plt.title('SBCM Fill Test: Filter Output vs RF Level')
    plt.xlim(0,1200)
    plt.ylim(0,60)
    plt.grid(True)
    plt.legend(loc='upper left')
    plt.tight_layout()
    plt.savefig(output_plot, dpi=200)
    plt.show()

if __name__ == "__main__":
    
    file_path = "/home/bouthsarath/sbcm_sim/fill_test/normal/8V_range/SBCM_fill_results.csv"  # Adjust the path if needed
    output_dir = "/home/bouthsarath/sbcm_sim/fill_test/rescaled/8V_range"
    output_table = "/home/bouthsarath/sbcm_sim/fill_test/rescaled/8V_range/fill_rescaled_table.csv"

    import os
    os.makedirs(output_dir, exist_ok=True)

    ## 8 V range plots
    data = read_sbcm_results(file_path)
    plot_individual_percentages(data, output_dir)
    plot_rescaled_setpoints(data, f"{output_dir}/combined_rescaled_plot.png")
    save_rescaled_table(data, output_table)
    print(f"Individual plots saved in {output_dir}")
    print(f"Combined plot saved as {output_dir}/combined_rescaled_plot.png")
    print(f"Rescaled table saved as {output_table}")

    ## 2 V range plots

