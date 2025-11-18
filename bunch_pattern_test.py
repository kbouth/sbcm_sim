import pyvisa
import time
import matplotlib.pyplot as plt
import numpy as np
import csv
from datetime import datetime, timedelta


def save_bunch_results(all_results, filename='SBCM_bunch_results.csv'):
    """Save bunch sweep results to CSV.

    Columns: bunch, index, voltage_V, mean_V
    """
    rows = []
    for bunch in sorted(all_results.keys()):
        means, voltages = all_results[bunch]
        for idx, (m, v) in enumerate(zip(means, voltages), start=1):
            try:
                voltage_v = float(v)
            except Exception:
                voltage_v = ''
            try:
                mean_v = float(m) if m is not None else ''
            except Exception:
                mean_v = ''
            rows.append((bunch, idx, voltage_v, mean_v))

    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['bunch', 'index', 'voltage_V', 'mean_V'])
        for r in rows:
            writer.writerow(r)

    print(f"Saved bunch sweep results to {filename}")


def create_bunch_plot(data_dict, bunches=None, save=True, show=True, out_fname=None, dir=''):
    """Plot Voltage (V) vs Signal mean (mV) for each bunch setting.

    data_dict: {bunch: (means_list, voltages_list)} ; means in volts
    """
    fig, ax = plt.subplots(figsize=(12, 8))
    if bunches is None:
        bunches = list(data_dict.keys())

    n = len(bunches)
    if n <= 10:
        cmap = plt.cm.get_cmap('tab10', n)
    elif n <= 20:
        cmap = plt.cm.get_cmap('tab20', n)
    else:
        cmap = plt.cm.get_cmap('hsv', n)

    colors = [cmap(i) for i in range(n)]

    for b, color in zip(bunches, colors):
        if b not in data_dict:
            continue
        means, volts = data_dict[b]
        pairs = [(v, m) for v, m in zip(volts, means) if m is not None]
        if not pairs:
            continue
        xs, ys = zip(*pairs)
        # convert mean to mV for plotting
        ys_mV = [y * 1000.0 for y in ys]
        ax.plot(xs, ys_mV, marker='o', linestyle='-', label=f'B = {b}', color=color)

    ax.set_xlabel('RF Level (V)')
    ax.set_ylabel('Filter Output (mV)')
    ax.grid(True)

    # Legend on right
    handles, labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(handles=handles, labels=labels, loc='upper left', bbox_to_anchor=(1.02, 1.0))
        plt.subplots_adjust(right=0.75)

    if save:
        if out_fname is None:
            if len(bunches) == 1:
                ax.set_title(f' (B = {bunches[0]})')
                out_fname = f'{dir}bunch_{bunches[0]}_sweep.png'
            else:
                ax.set_title('RF Level vs Filter Output')
                out_fname = f'{dir}bunch_sweep_combined.png'
        plt.savefig(out_fname, dpi=200, bbox_inches='tight')
        print(f"Saved plot to {out_fname}")

    try:
        if show:
            plt.show()
        else:
            plt.close()
    except Exception:
        pass


def initialize_pulse_generator(pulseGen):
    # initialize the pulse generator
    # Configure Source 1 (monitoring output)
    pulseGen.write("SOURCE1:PULSE1:WIDTH 20ns")
    pulseGen.write("SOURCE1:PULSE1:DELAY 0s")
    pulseGen.write("SOURCE1:PERIOD 264ns")
    pulseGen.write("SOURCE1:VOLTAGE:LEVEL:IMMEDIATE:OFFSET 0V")
    pulseGen.write("SOURCE1:INVERT 0")
    pulseGen.write("SOURCE1:BURST:NCYCLES 1")
    pulseGen.write("SOURCE1:INITDELAY 0s")


    # Configure Source 2 (main test output)
    pulseGen.write("SOURCE2:PULSE1:WIDTH 20ns")
    pulseGen.write("SOURCE2:PULSE1:DELAY 0s")
    pulseGen.write("SOURCE2:PERIOD 264ns")
    pulseGen.write("SOURCE2:VOLTAGE:LEVEL:IMMEDIATE:OFFSET 0V")
    pulseGen.write("SOURCE2:INVERT 0")
    pulseGen.write("SOURCE2:BURST:NCYCLES 1")
    pulseGen.write("SOURCE2:INITDELAY 0s")

    # Configure triggering
    pulseGen.write("TRIGGER:MODE BURST")
    pulseGen.write("TRIGGER:SOURCE TIMER")
    pulseGen.write("TRIGGER:TIMER 2640 ns")
    pulseGen.write("TRIGGER:OUTPUT:AMPLITUDE 1.65 V")
    pulseGen.write("TRIGGER:OUTPUT:DELAY 0 s")
    pulseGen.write("TRIGGER:OUTPUT:POLARITY POSITIVE")
    pulseGen.write("TRIGGER:OUTPUT ENABLE ON")
    pulseGen.write("TRIGGER:OUTPUT:SOURCE OUT2")

    pulseGen.write("SOURCE2:VOLTAGE:LEVEL:IMMEDIATE:HIGH 1V")
    pulseGen.write("SOURCE2:VOLTAGE:LEVEL:IMMEDIATE:LOW 0V")

    pulseGen.write("SOURCE1:VOLTAGE:LEVEL:IMMEDIATE:HIGH 1V")
    pulseGen.write("SOURCE1:VOLTAGE:LEVEL:IMMEDIATE:LOW 0V")

    # Enable both outputs
    pulseGen.write("OUTPUT1 ON")
    pulseGen.write("OUTPUT2 ON")
    pulseGen.write("PULSEGENCONTROL:START")
    print("Pulse Generator configured and started.")

def initialize_oscilloscope(scope):
    # Initialize the oscilloscope
    scope.write("DATA:SOURCE CH1")
    scope.write("CH1:SCALE 0.5")
    scope.write('CH1:POS 5')
    scope.write('HOR:RECO 5000')
    scope.write("HORIZONTAL:SCALE 10e-6")
    scope.write('HORIZONTAL:POS 50')
    
def get_mean_measurement(scope, n_readings: int = 16):
    """Take n_readings mean measurements from channel 1 and return their average.

    Returns (mean, actual_count) where actual_count is the number of successful
    readings used to compute the average (<= n_readings).
    """
    # Configure the scope to have a mean measurement for CH1 available
    scope.write("MEASUREMENT:ADDMEAS MEAN CHANNEL1")
    scope.write("MEASUREMENT:MEAS1:STATE ON")
    # Small wait to let the measurement register
    time.sleep(0.1)

    readings = []
    for i in range(n_readings):
        try:
            # Query the per-acquisition mean result
            val = scope.query("MEASUREMENT:MEAS1:RESULT:CURRENTACQ:MEAN?")
            readings.append(float(val))
        except Exception:
            # ignore single-sample failures and continue
            pass
        # short pause between acquisitions to allow the scope to acquire
        time.sleep(0.1)

    if not readings:
        raise RuntimeError(f"No valid mean readings obtained (attempted {n_readings}).")

    avg = sum(readings) / len(readings)
    return avg, len(readings)

def main():
    
    bunch_settings = (
        (1,2640), #[0] = Bunch number, [1] = pulse period in ns
        (2,1320),
        (3,880),
        (4,660),
        (5,528),
        (6,440),
        (8,330),
        (10,264),
        (11,240),
        (12,220),
        (15,176),
        (16,165),
        (20,132)
    )

    # voltage_levels = [0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6]  # in Volts

    rm = pyvisa.ResourceManager()
    try: 
        pulseGen = rm.open_resource("TCPIP0::10.0.142.182::INSTR")
        print("Pulse Generator ID:", pulseGen.query("*IDN?"))
        pulseGen.timeout = 10000
        pulseGen.clear() 
    except Exception as e:
        print("Error connecting to Pulse Generator:", e)
        rm.close()

    try: 
        scope = rm.open_resource("TCPIP0::10.0.142.151::inst0::INSTR") # Adjust IP
        print("TEKMS064B found:", scope.query("*IDN?"))
        scope.timeout = 10000
        scope.clear() 
    except Exception as e: 
        print("TEKMS064B not found:", e)
        rm.close()

    initialize_pulse_generator(pulseGen)
    initialize_oscilloscope(scope)
    
    input("Press Enter to start test")
    
    # Results container: {bunch_num: (mean_values_list, voltage_list)}
    all_results = {}
    all_results_small = {}

    while True: 

        user_input = input("'a' run first test (0.5 - 6 V) / 'b' run second test (0.5 - 2 V) / 'q' to quit: ")
        if user_input.lower() == 'q':
            print("Exiting test.")
            break
        elif user_input.lower() == 'a':
            voltage_levels = [0.50,0.79,1.08,1.37,1.66,1.95,2.24,2.53,2.82,3.11,3.39,3.68,3.97,4.26,4.55,4.84,5.13,5.42,5.71,6.00]  # in Volts
            print("Running test with voltage levels 0.5 V to 6 V.")
        elif user_input.lower() == 'b':
            voltage_levels = [0.50,0.55,0.61,0.66,0.71,0.76,0.82,0.87,0.92,0.97,1.03,1.08,1.13,1.18,1.24,1.29,1.34,1.39,1.45,1.50,1.55,1.61,1.66,1.71,1.76,1.82,1.87,1.92,1.97,2.00]  # in Volts
            print("Running test with voltage levels 0.5 V to 2 V.")
        else:
            print("Invalid input. Please enter 'a', 'b', or 'q'.")
            continue

        for bunch_num, pulse_period in bunch_settings:
            print(f"\n=== Testing bunch pattern: {bunch_num} bunches, {pulse_period}ns period ===")
            # Update both outputs with the same bunch pattern
            pulseGen.write(f"SOURCE1:PERIOD {pulse_period}ns")
            pulseGen.write(f"SOURCE1:BURST:NCYCLES {bunch_num}")
            pulseGen.write(f"SOURCE2:PERIOD {pulse_period}ns")
            pulseGen.write(f"SOURCE2:BURST:NCYCLES {bunch_num}")
            time.sleep(1)  # small wait for settings to take effect

            mean_values = []
            voltages = []

            for v in voltage_levels:
                print(f"  Setting pulse amplitude to {v:.2f} V")
                # set the high level to v volts, low to 0V for both outputs
                try:
                    # Update output 1 (monitoring)
                    pulseGen.write(f"SOURCE1:VOLTAGE:LEVEL:IMMEDIATE:HIGH {v}V")
                    pulseGen.write(f"SOURCE1:VOLTAGE:LEVEL:IMMEDIATE:LOW 0V")
                    # Update output 2 (test)
                    pulseGen.write(f"SOURCE2:VOLTAGE:LEVEL:IMMEDIATE:HIGH {v}V")
                    pulseGen.write(f"SOURCE2:VOLTAGE:LEVEL:IMMEDIATE:LOW 0V")
                except Exception as e:
                    print(f"Warning: failed to set pulse amplitude on generator: {e}")

                # allow settling
                time.sleep(2)

                try:
                    mean_v, used = get_mean_measurement(scope)
                    print(f"    Measured mean: {mean_v:.4f} V (avg of {used})")
                except Exception as e:
                    print(f"    Error measuring mean: {e}")
                    mean_v = None

                mean_values.append(mean_v)
                voltages.append(v)

            # store and save
            if user_input.lower() == 'a':
                all_results[bunch_num] = (mean_values, voltages)
                try:
                    save_bunch_results(all_results, filename='/bunch_test/normal/6V_range/SBCM_bunch_results.csv')
                except Exception as e:
                    print(f"Warning: failed to save bunch CSV: {e}")
            elif user_input.lower() == 'b':
                all_results_small[bunch_num] = (mean_values, voltages)
                try:
                    save_bunch_results(all_results_small,filename='/bunch_test/normal/2V_range/SBCM_bunch_results.csv')
                except Exception as e:
                    print(f"Warning: failed to save bunch CSV: {e}")
            else:
                print("Unexpected state: unknown test type.")

            # save per-bunch plot
            if user_input.lower() == 'a':
                try:
                    create_bunch_plot(all_results, [bunch_num], save=True, show=False,dir='/bunch_test/normal/6V_range/')
                except Exception as e:
                    print(f"Warning: failed to save plot for bunch {bunch_num}: {e}")
            elif user_input.lower() == 'b':
                try:
                    create_bunch_plot(all_results_small, [bunch_num], save=True, show=False,dir='/bunch_test/normal/2V_range/')
                except Exception as e:
                    print(f"Warning: failed to save plot for bunch {bunch_num}: {e}")

            # small pause between bunch patterns
            time.sleep(2)
   

    # After all bunch patterns, save combined results and a combined plot
    if user_input.lower() == 'a':
        try:
            save_bunch_results(all_results, filename='/bunch_test/normal/6V_range/SBCM_bunch_results.csv')
        except Exception as e:
            print(f"Warning: failed to save final bunch CSV: {e}")

        try:
            create_bunch_plot(all_results, save=True, show=True,dir='/bunch_test/normal/6V_range/')
        except Exception as e:
            print(f"Warning: failed to create combined bunch plot: {e}")
    elif user_input.lower() == 'b':
        try:
            save_bunch_results(all_results_small, filename='/bunch_test/normal/2V_range/SBCM_bunch_results.csv')
        except Exception as e:
            print(f"Warning: failed to save final bunch CSV: {e}")

        try:
            create_bunch_plot(all_results_small, save=True, show=True,dir='/bunch_test/normal/2V_range/')
        except Exception as e:
            print(f"Warning: failed to create combined bunch plot: {e}")

    rm.close()



if __name__ == "__main__":
    main()
