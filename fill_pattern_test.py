import pyvisa
import time
import matplotlib.pyplot as plt
import numpy as np
import csv
from datetime import datetime, timedelta

def create_plot(data_dict, percentages=None, save=True, show=True, file_dir=''):
    """Create a plot from the collected data.
    
    Args:
        data_dict: Dictionary mapping percentage to (means, setpoints) tuples
        percentages: List of percentages to plot, or None for all
        save: Whether to save the plot to a file
    """
    plt.figure(figsize=(15, 9))  # Increased figure size
    
    if percentages is None:
        percentages = list(data_dict.keys())
    
    colors = plt.cm.tab10(np.linspace(0, 1, len(percentages)))
    intersections = []
    
    for percent, color in zip(percentages, colors):
        if percent not in data_dict:
            continue
            
        means, setpoints = data_dict[percent]
        plot_pairs = [(m, s) for m, s in zip(means, setpoints) if m is not None]
        if not plot_pairs:
            continue
            
        plot_pairs.sort(key=lambda t: t[0])
        x_vals, y_vals = zip(*plot_pairs)
        # Convert both axes to mV for plotting
        x_vals_mV = [v * 1000.0 for v in x_vals]
        y_vals_mV = [v * 1000.0 for v in y_vals]
        
        plt.plot(x_vals_mV, y_vals_mV, marker='o', linestyle='-', 
                 label=f'{percent}% Fill', color=color)
        
        # Find intersection with 1010mV line using interpolation
        if x_vals_mV[0] <= 1010 <= x_vals_mV[-1]:
            # Find the points around 1010mV
            for i in range(len(x_vals_mV)-1):
                if x_vals_mV[i] <= 1100 <= x_vals_mV[i+1]:
                    # Linear interpolation
                    x1, x2 = x_vals_mV[i], x_vals_mV[i+1]
                    y1, y2 = y_vals_mV[i], y_vals_mV[i+1]
                    y_intersect = y1 + (1010 - x1) * (y2 - y1) / (x2 - x1)
                    intersections.append((percent, y_intersect))
                    plt.plot(1010, y_intersect, 'x', color=color, markersize=10)
                    break
    
    # Add vertical line at 1010mV
    plt.axvline(x=1010, color='red', linestyle='--', label='1010mV')
    
    plt.xlabel('Filter Output (mV)')
    plt.ylabel('RF Level (mV)')
    plt.title('SBCM Fill Test: Filter Output vs RF Level')
    plt.xlim(0,12500)
    plt.ylim(0,2300)
    plt.grid(True)
    plt.legend()
    
    # Add intersection points text
    if intersections:
        text = "Intersections at 1010mV:\n" + "\n".join(
            f"{percent}%: {y:.1f}mV" for percent, y in sorted(intersections)
        )
        plt.text(0.02, 0.98, text, transform=plt.gca().transAxes,
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    plt.tight_layout()
    
    if save:
        if len(percentages) == 1:
            out_fname = f'{file_dir}SBCM_fill_{percentages[0]}.png'
        else:
            out_fname = f'{file_dir}SBCM_fill_combined.png'
        plt.savefig(out_fname)
        print(f"Saved plot to {out_fname}")
    
    try:
        if show:
            plt.show()
        else:
            # close the figure when not showing to free resources
            plt.close()
    except Exception:
        pass


def save_results_table(all_results, file_dir=''):
    """Save combined results to a CSV file.

    The CSV columns are: percentage, index, setpoint_mV, mean_mV
    """
    # Flatten and write rows sorted by percentage for consistency
    rows = []
    for percent in sorted(all_results.keys(), reverse=False):
        means, setpoints = all_results[percent]
        for idx, (m, s) in enumerate(zip(means, setpoints), start=1):
            # setpoints are expected in volts in the code; convert to mV
            try:
                setpoint_mV = float(s) * 1000.0
            except Exception:
                setpoint_mV = ''
            try:
                mean_mV = float(m) * 1000.0 if m is not None else ''
            except Exception:
                mean_mV = ''
            rows.append((percent, idx, setpoint_mV, mean_mV))

    filename = file_dir + 'SBCM_fill_results.csv'

    # Write CSV
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['percentage', 'index', 'setpoint_mV', 'mean_mV'])
        for r in rows:
            writer.writerow(r)

    print(f"Saved combined results to {filename}")

class PercentageParam:

    ## Set points for larger range tests (0.5 V to 8 V)
    fill_100 = [18, 36, 54, 72, 89, 107, 125, 143, 161, 178, 196, 214, 232, 250, 268, 285, 303, 321, 339, 357, 372]
    fill_90 = [20, 39, 59, 78, 98, 117, 137, 156, 176, 195, 215, 234, 254, 273, 293, 312, 332, 351, 371, 390, 414]
    fill_80 = [21, 43, 64, 86, 107, 129, 150, 172, 193, 215, 236, 258, 279, 301, 322, 344, 365, 387, 408, 430, 451]
    fill_70 = [24, 47, 71, 95, 119, 143, 166, 190, 214, 238, 262, 285, 309, 333, 357, 381, 404, 428, 452, 476, 499]
    fill_60 = [27, 54, 82, 109, 137, 164, 192, 219, 247, 274, 302, 329, 357, 384, 412, 439, 467, 494, 522, 549, 571]
    fill_50 = [31, 63, 94, 126, 158, 189, 221, 253, 284, 316, 347, 379, 411, 442, 474, 506, 537, 569, 601, 632, 658]
    fill_40 = [39, 78, 118, 157, 197, 236, 276, 315, 355, 394, 434, 473, 513, 552, 592, 631, 671, 710, 750, 789, 826]
    fill_30 = [61, 122, 183, 244, 305, 366, 427, 488, 549, 610, 671, 732, 793, 854, 915, 976, 1037, 1098, 1159, 1220, 1278]
    fill_20 = [46,99,154,207,261,315,381,422,471,523,580,641,704,766,834,882,951,1041,1165,1375,1715]
    fill_10 = [34,74,112,152,193,236,279,315,360,398,440,482,534,578,629,685,733,793,837,886,958]
    fill_5 = [37,77,124,163,209,250,298,341,390,434,482,528,579,627,708,770,832,872,927,1000,1130]
    fill_2 = [71,125,164,223,279,330,379,437,500,570,627,732,829,949,1024,1037,1168,1330,1472,1682,1872]
    fill_1 = [22,66,116,215,238,289,356,407,457,538,599,691,767,838,959,1057,1130,1300,1429,1629,1797]

    ## Set points for smaller range tests (0.5 V to 2 V)
    fill_100_small=[5,9,14,18,22,27,31,36,40,44,49,53,57,62,66,70,75,79,83,84,85]
    fill_90_small=[5,10,15,20,25,30,34,39,44,49,54,58,63,68,73,78,82,87,92,94,95]
    fill_80_small=[5,10,15,20,25,30,35,41,46,51,56,61,66,71,76,81,86,92,97,101,104]
    fill_70_small=[6,12,17,22,28,33,38,44,49,54,60,65,70,76,81,86,92,97,102,108,119]
    fill_60_small=[7,13,20,26,33,39,46,52,59,66,72,79,85,92,98,105,112,118,125,129,131]
    fill_50_small=[8,15,23,30,38,46,53,61,69,76,84,92,99,107,115,122,130,138,145,149,151]
    fill_40_small=[11,22,32,43,53,64,74,85,95,106,116,127,137,148,158,169,179,190,200,210,220]
    fill_30_small=[12,24,36,48,61,73,85,97,109,122,134,146,158,170,183,195,207,219,232,240,243]
    fill_20_small=[19,38,57,76,95,114,133,152,171,190,209,228,247,266,285,304,323,342,361,374,381]
    fill_10_small=[28,56,84,112,140,168,196,224,252,280,308,336,364,392,420,448,476,504,532,560,578]
    fill_5_small = [37,77,124,163,209,250,298,341,390,434,482,528,579,627,708,770,832,872,927,1000,1130]
    fill_2_small = [71,125,164,223,279,330,379,437,500,570,627,732,829,949,1024,1037,1168,1330,1472,1682,1872]
    fill_1_small = [22,66,116,215,238,289,356,407,457,538,599,691,767,838,959,1057,1130,1300,1429,1629,1797]

    def get_fill_values(self, percentage):
        if percentage == 100:
            return self.fill_100
        elif percentage == 90:
            return self.fill_90
        elif percentage == 80:
            return self.fill_80
        elif percentage == 70:
            return self.fill_70
        elif percentage == 60:
            return self.fill_60
        elif percentage == 50:
            return self.fill_50
        elif percentage == 40:
            return self.fill_40
        elif percentage == 30:
            return self.fill_30
        elif percentage == 20:
            return self.fill_20
        elif percentage == 10:
            return self.fill_10
        elif percentage == 5:
            return self.fill_5
        elif percentage == 2:
            return self.fill_2
        elif percentage == 1:
            return self.fill_1
        else:
            raise ValueError("Percentage must be one of the predefined values.")
        
    def get_fill_small_values(self, percentage):
        if percentage == 100:
            return self.fill_100_small
        elif percentage == 90:
            return self.fill_90_small
        elif percentage == 80:
            return self.fill_80_small
        elif percentage == 70:
            return self.fill_70_small
        elif percentage == 60:
            return self.fill_60_small
        elif percentage == 50:
            return self.fill_50_small
        elif percentage == 40:
            return self.fill_40_small
        elif percentage == 30:
            return self.fill_30_small
        elif percentage == 20:
            return self.fill_20_small
        elif percentage == 10:
            return self.fill_10_small
        elif percentage == 5:
            return self.fill_5_small
        elif percentage == 2:
            return self.fill_2_small
        elif percentage == 1:
            return self.fill_1_small
        else:
            raise ValueError("Percentage must be one of the predefined values.")



def initialize_pulse_generator(pulseGen):
    # initialize the pulse generator
    pulseGen.write("OUTPUT1 OFF")
    pulseGen.write("SOURCE:PULM:STATE OFF")
    pulseGen.write("UNIT:POW V")
    pulseGen.write("SOURCE:FREQUENCY:CW 499680000")  # 499.68 MHz
    pulseGen.write("SOURCE:FREQUENCY:MODE CW")
    pulseGen.write("SOURCE:FREQUENCY:OFFSET 0")
    pulseGen.write("SOURCE:POW 0.100") # 100 mV
    pulseGen.write("SOURCE:PULM:MODE SINGLE")
    pulseGen.write("SOURCE:PULM:TRIG:MODE AUTO")
    pulseGen.write("SOURCE:PULM:PER 2.64 us")  # 2.64 us period
    pulseGen.write("SOURCE:PULM:WIDT 2.64 us") # 90% fill
    pulseGen.write("SOURCE:PULM:OUTPUT:SYNC OFF")
    time.sleep(1)
    pulseGen.write("SOURCE:PULM:STATE OFF")
    pulseGen.write("OUTPUT1 ON")
    print("Pulse Generator configured and started.")

def initialize_oscilloscope(scope):
    # Initialize the oscilloscope
    scope.write("DATA:SOURCE CH1")
    scope.write("CH1:SCALE 2")
    scope.write('CH1:POS -2')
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
    Percent = PercentageParam()
    # Store results for each percentage
    all_results = {}  # {percentage: (mean_values, setpoints)}
    all_results_small = {}  # For small setpoints

    rm = pyvisa.ResourceManager()
    try: 
        pulseGen = rm.open_resource("TCPIP0::10.0.142.183::INSTR")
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
    
    ############### EDIT HERE FOR FILE PATHS ###############

    file_dir = '/home/bouthsarath/sbcm_sim/fill_test/normal/'

    #########################################################

    input("Press Enter to start test")

    # Available percentages for auto-run mode
    VALID_PERCENTAGES = [100, 90, 80, 70, 60, 50, 40, 30, 20, 10, 5, 2, 1]
    
    # Interactive mode: user sets percentage (0-100), plots results (p), runs all (a), or quits (q)
    while True:
        user_in = input("Enter: percentage (0-100) / 'p' plot / 'a' run first test (1-8 V) / 'b' run second test (1-2 V) / 'q' quit: ").strip().lower()
        if user_in == 'q':
            break
        elif user_in == 'a':
            print("\nRunning first test (Filter Out: 0.5 - 8 V)...")
            total_points = len(VALID_PERCENTAGES) * len(Percent.get_fill_values(VALID_PERCENTAGES[0]))
            est_time = total_points * 2.5  # ~2.5s per measurement including overhead
            print(f"Estimated total time: {timedelta(seconds=int(est_time))}")
            start_time = datetime.now()
            
            for idx, auto_percent in enumerate(VALID_PERCENTAGES, 1):
                elapsed = datetime.now() - start_time
                if idx > 1:  # Can estimate remaining time after first percentage
                    est_remaining = (elapsed / (idx-1)) * (len(VALID_PERCENTAGES) - (idx-1))
                    print(f"\n=== Testing {auto_percent}% fill ({idx}/{len(VALID_PERCENTAGES)}) - Est. remaining: {est_remaining.seconds//60}m {est_remaining.seconds%60}s ===")
                else:
                    print(f"\n=== Testing {auto_percent}% fill ({idx}/{len(VALID_PERCENTAGES)}) ===")
                
                if(auto_percent != 100):
                    pulseGen.write("SOURCE:PULM:STATE ON")
                    pulse_width = 2.64e-6 * (auto_percent / 100)
                    pulseGen.write(f"SOURCE:PULM:WIDT {pulse_width:.9f} s")
                    print(f"Set pulse width to {pulse_width*1e6:.3f} us ({auto_percent}%)")
                else:
                    pulseGen.write("SOURCE:PULM:WIDT 2.64 us")
                    pulseGen.write("SOURCE:PULM:STATE OFF")
                    print("Set pulse width to 2.64 us (100%)")
                
                # Wait for signal to stabilize
                time.sleep(2)

                percent_setpoints = Percent.get_fill_values(int(auto_percent))
                # Convert integer setpoints to floats and divide by 1000 for units (e.g., V)
                percent_setpoints = [float(x) / 1000.0 for x in percent_setpoints]
            

                mean_values = []
                for sp_idx, setpoint in enumerate(percent_setpoints, 1):
                    points_done = ((idx-1) * len(percent_setpoints)) + sp_idx
                    progress = points_done / total_points * 100
                    print(f"[{progress:3.1f}%] Setting amplitude to {setpoint:.3f}V ({sp_idx}/{len(percent_setpoints)})")
                    pulseGen.write(f"SOURCE:POW {setpoint:.3f}")
                    time.sleep(2)  # Reduced from 2s - should still be stable
                    try:
                        mean_value, used = get_mean_measurement(scope)
                        print(f"Mean value (avg of {used} readings): {mean_value:.3f} V")
                    except Exception as e:
                        print(f"Error reading mean measurement: {e}")
                        mean_value = None
                    mean_values.append(mean_value)
                
                # Store results for this percentage
                all_results[auto_percent] = (mean_values, percent_setpoints)
                # Save combined results to CSV after each percentage completes
                try:
                    save_results_table(all_results,file_dir=file_dir+'8V_range/')
                except Exception as e:
                    print(f"Warning: failed to save results CSV: {e}")
                # Also save an individual plot for this percentage (don't show)
                try:
                    create_plot(all_results, [auto_percent], save=True, show=False,file_dir=file_dir+'8V_range/')
                except Exception as e:
                    print(f"Warning: failed to save individual plot for {auto_percent}%: {e}")
            
            # After collecting all data, create combined plot
            print("\nAll percentages completed. Creating combined plot...")
            create_plot(all_results,file_dir=file_dir)
            continue

        elif user_in == 'b':

            print("\nRunning second test (Filter Out: 0.5 V - 2 V)...")
            total_points = len(VALID_PERCENTAGES) * len(Percent.get_fill_small_values(VALID_PERCENTAGES[0]))
            est_time = total_points * 2.5  # ~2.5s per measurement including overhead
            print(f"Estimated total time: {timedelta(seconds=int(est_time))}")
            start_time = datetime.now()
            
            for idx, auto_percent in enumerate(VALID_PERCENTAGES, 1):
                elapsed = datetime.now() - start_time
                if idx > 1:  # Can estimate remaining time after first percentage
                    est_remaining = (elapsed / (idx-1)) * (len(VALID_PERCENTAGES) - (idx-1))
                    print(f"\n=== Testing {auto_percent}% fill ({idx}/{len(VALID_PERCENTAGES)}) - Est. remaining: {est_remaining.seconds//60}m {est_remaining.seconds%60}s ===")
                else:
                    print(f"\n=== Testing {auto_percent}% fill ({idx}/{len(VALID_PERCENTAGES)}) ===")
                
                if(auto_percent != 100):
                    pulseGen.write("SOURCE:PULM:STATE ON")
                    pulse_width = 2.64e-6 * (auto_percent / 100)
                    pulseGen.write(f"SOURCE:PULM:WIDT {pulse_width:.9f} s")
                    print(f"Set pulse width to {pulse_width*1e6:.3f} us ({auto_percent}%)")
                else:
                    pulseGen.write("SOURCE:PULM:WIDT 2.64 us")
                    pulseGen.write("SOURCE:PULM:STATE OFF")
                    print("Set pulse width to 2.64 us (100%)")
                
                # Wait for signal to stabilize
                time.sleep(2)

                percent_setpoints = Percent.get_fill_small_values(int(auto_percent))
                # Convert integer setpoints to floats and divide by 1000 for units (e.g., V)
                percent_setpoints = [float(x) / 1000.0 for x in percent_setpoints]
            

                mean_values = []
                for sp_idx, setpoint in enumerate(percent_setpoints, 1):
                    points_done = ((idx-1) * len(percent_setpoints)) + sp_idx
                    progress = points_done / total_points * 100
                    print(f"[{progress:3.1f}%] Setting amplitude to {setpoint:.3f}V ({sp_idx}/{len(percent_setpoints)})")
                    pulseGen.write(f"SOURCE:POW {setpoint:.3f}")
                    time.sleep(2)  # Reduced from 2s - should still be stable
                    try:
                        mean_value, used = get_mean_measurement(scope)
                        print(f"Mean value (avg of {used} readings): {mean_value:.3f} V")
                    except Exception as e:
                        print(f"Error reading mean measurement: {e}")
                        mean_value = None
                    mean_values.append(mean_value)
                
                # Store results for this percentage
                all_results_small[auto_percent] = (mean_values, percent_setpoints)
                # Save combined results to CSV after each percentage completes
                try:
                    save_results_table(all_results_small,file_dir=file_dir+'2V_range/')
                except Exception as e:
                    print(f"Warning: failed to save results CSV: {e}")
                # Also save an individual plot for this percentage (don't show)
                try:
                    create_plot(all_results_small, [auto_percent], save=True, show=False,file_dir=file_dir+'2V_range/')
                except Exception as e:
                    print(f"Warning: failed to save individual plot for {auto_percent}%: {e}")
            
            # After collecting all data, create combined plot
            print("\nAll percentages completed. Creating combined plot...")
            create_plot(all_results,file_dir=file_dir)
            continue   
        elif user_in == 'p':
            if not all_results:
                print("No measurements taken yet.")
                continue
                
            while True:
                plot_opt = input("Plot options:\n1) Single percentage\n2) All percentages\nChoice (1/2): ").strip()
                if plot_opt == '1':
                    print("\nAvailable percentages:", sorted(all_results.keys()))
                    try:
                        p = float(input("Enter percentage to plot: "))
                        if p in all_results:
                            create_plot(all_results, [p])
                            break
                        else:
                            print("Percentage not found in results.")
                    except ValueError:
                        print("Invalid input. Enter a number.")
                elif plot_opt == '2':
                    create_plot(all_results)
                    break
                else:
                    print("Invalid choice. Enter 1 or 2.")
            continue
            
        try:
            percentage = float(user_in)
        except ValueError:
            print("Invalid input. Enter a number between 0-100, 'p' to plot, or 'q' to quit")
            continue
    
        if not (0 <= percentage <= 100):
            print("Percentage must be between 0 and 100.")
            continue
        
        if(percentage != 100):
            pulseGen.write("SOURCE:PULM:STATE ON")
            pulse_width = 2.64e-6 * (percentage / 100)
            pulseGen.write(f"SOURCE:PULM:WIDT {pulse_width:.9f} s")
            print(f"Set pulse width to {pulse_width*1e6:.3f} us ({percentage}%)")
        else:
            pulseGen.write("SOURCE:PULM:WIDT 2.64 us")
            pulseGen.write("SOURCE:PULM:STATE OFF")
            print("Set pulse width to 2.64 us (100%)")
        
        # Wait for signal to stabilize
        time.sleep(2)

        percent_setpoints = Percent.get_fill_values(int(percentage))
        # Convert integer setpoints to floats and divide by 1000 for units (e.g., V)
        percent_setpoints = [float(x) / 1000.0 for x in percent_setpoints]
    

        mean_values = []
        for setpoint in percent_setpoints:
            pulseGen.write(f"SOURCE:POW {setpoint:.3f}")
            print(f"Set pulse amplitude to {setpoint:.3f} V")
            time.sleep(2)  # Wait for signal to stabilize
            # Read and display the mean measurement
            try:
                mean_value, used = get_mean_measurement(scope)
                print(f"Mean value (avg of {used} readings): {mean_value:.3f} V")
            except Exception as e:
                print(f"Error reading mean measurement: {e}")
                mean_value = None
            mean_values.append(mean_value)
            
        # Store results for this percentage
        all_results[percentage] = (mean_values, percent_setpoints)
        # Save combined results to CSV after each percentage completes
        try:
            save_results_table(all_results,file_dir=file_dir+'8V_range/')
        except Exception as e:
            print(f"Warning: failed to save results CSV: {e}")
        
        # Automatically plot the current percentage
        create_plot(all_results, [percentage],file_dir=file_dir+'8V_range/')

    rm.close()



if __name__ == "__main__":
    main()
