import csv
import matplotlib.pyplot as plt

def read_bunch_results(file_path):
    """Read the bunch results from a CSV file."""
    data = {}
    with open(file_path, 'r') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            bunch = int(row['bunch'])
            voltage = float(row['voltage_V'])
            filter_output = float(row['mean_V'])

            if bunch not in data:
                data[bunch] = {'voltage': [], 'filter': []}

            data[bunch]['voltage'].append(voltage)
            data[bunch]['filter'].append(filter_output)

    return data

def save_rescaled_table(data, output_file):
    """Save the rescaled filter outputs to a new CSV file."""
    with open(output_file, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['bunch', 'index', 'filter_v', 'rf_level_v'])

        for bunch, values in data.items():
            rescaled_outputs = [fo * (bunch / 20) for fo in values['filter']]
            for idx, (volt, rescaled) in enumerate(zip(values['voltage'], rescaled_outputs), start=1):
                writer.writerow([bunch, idx, rescaled, volt])

def plot_rescaled_filter_outputs(data, output_plot):
    """Plot rescaled filter outputs based on bunch and save the plot."""
    plt.figure(figsize=(12, 8))

    for bunch, values in data.items():
        rescaled_outputs = [fo * (bunch / 20) * 1000 for fo in values['filter']]  # Convert to mV
        plt.plot(rescaled_outputs, values['voltage'], marker='o', linestyle='-', label=f'B = {bunch}')

    plt.ylabel('RF Level (V)')
    plt.xlabel('Filter Output (mV)')
    plt.title('SBCM Bunch Test: Filter Output vs RF Level')
    plt.grid(True)
    plt.legend(loc='upper right')
    plt.tight_layout()
    plt.savefig(output_plot, dpi=200)
    plt.show()

def plot_individual_and_combined(data, output_dir):
    """Plot individual bunches and a combined plot."""
    combined_plot_path = f"{output_dir}/combined_bunch_plot.png"
    plt.figure(figsize=(12, 8))

    for bunch, values in data.items():
        rescaled_outputs = [fo * (bunch / 20) * 1000 for fo in values['filter']]  # Convert to mV
        plt.plot(rescaled_outputs, values['voltage'], marker='o', linestyle='-', label=f'B = {bunch}')

        # Individual plot for each bunch
        plt.figure(figsize=(10, 6))
        plt.plot(rescaled_outputs, values['voltage'], marker='o', linestyle='-', label=f'B = {bunch}')
        plt.ylabel('RF Level (V)')
        plt.xlabel('Filter Output (mV)')
        plt.title(f'SBCM Bunch Test: Filter Output vs RF Level (B = {bunch})')
        plt.grid(True)
        plt.legend(loc='upper right')
        plt.tight_layout()
        individual_plot_path = f"{output_dir}/bunch_{bunch}_plot.png"
        plt.savefig(individual_plot_path, dpi=200)
        plt.close()

    # Combined plot
    plt.ylabel('RF Level (V)')
    plt.xlabel('Filter Output (mV)')
    plt.title('SBCM Bunch Test: Combined Filter Output vs RF Level')
    plt.grid(True)
    plt.legend(loc='upper right')
    plt.tight_layout()
    plt.savefig(combined_plot_path, dpi=200)
    plt.close()

if __name__ == "__main__":
    file_path = "/home/bouthsarath/sbcm_sim/bunch_test/normal/SBCM_bunch_results.csv"  # Adjust the path if needed
    output_dir = "/home/bouthsarath/sbcm_sim/bunch_test/rescaled"
    output_table = "/home/bouthsarath/sbcm_sim/bunch_test/rescaled/bunch_rescaled_table.csv"

    import os
    os.makedirs(output_dir, exist_ok=True)

    data = read_bunch_results(file_path)
    plot_individual_and_combined(data, output_dir)
    save_rescaled_table(data, output_table)
    print(f"Plots saved in {output_dir}")
    print(f"Rescaled table saved as {output_table}")