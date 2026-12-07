import h5py
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter
import math
import pandas as pd
import pulp
from datetime import datetime, timedelta

maker_style = [
                'o',
                's',
                'd',
                '*',
                '^',
                'p',
                'X',
                'P',
                'v'
                ]
hex_colors_bw = [
    "#565656",
    "#6B6B6B",
    "#808080",
    "#969696",
    "#ACACAC",
    "#C2C2C2",
    "#D8D8D8"
            ]
hex_colors = [
    "#67000D",
    "#A50F15",
    "#CB181D",
    "#EF3B2C",
    "#FB6A4A",
    "#FC9272",
    "#FCBBA1",
    "#FEE0D2"
    ]
hex_colors_blue = [
    "#08306b",
    "#08519c",
    "#2171b5",
    "#4292c6",
    "#6baed6",
    "#9ecae1",
    "#c6dbef",
    "#deebf7",
    ]
hex_colors_mix = [
    "#08306b",
    "#08519c",
    "#2171b5",
    "#4292c6",
    "#6baed6",
    "#565656",
    "#6B6B6B",
    "#808080",
    "#969696",
    ]
# Set font to sans-serif for a scientific look
plt.rcParams.update({
        'font.family': 'sans-serif',
        'font.size': 14,
        'axes.labelsize': 14,
        'axes.titlesize': 16,
        'xtick.labelsize': 14,
        'ytick.labelsize': 16,
        'legend.fontsize': 14,
        'lines.linewidth': 1.5,
        'lines.markersize': 6,
        'mathtext.fontset': 'cm',
    })

def plot():
    data = np.loadtxt('texlium_331_9.txt',skiprows=1)
    time = data[:,0]
    voltage = data[:,1]

    plt.plot(time*1e9,voltage)
    plt.show()
    
if __name__ == '__main__':

    #Input file and channel
    fname = ["02_12_pelletron/saida_fonte/texlium_331_1.h5",
             "02_12_pelletron/saida_fonte/texlium_331_2.h5",
             "02_12_pelletron/saida_fonte/texlium_331_3.h5",
             "02_12_pelletron/saida_fonte/texlium_331_4.h5",
             "02_12_pelletron/saida_fonte/texlium_331_5.h5",
             "02_12_pelletron/saida_fonte/texlium_331_6.h5",
             "02_12_pelletron/saida_fonte/texlium_331_7.h5",
             "02_12_pelletron/saida_fonte/texlium_331_8.h5",
             "02_12_pelletron/saida_fonte/texlium_331_9.h5"
             ]
    ch = "Channel 1"
    channel_offset_ns = [515.0,
                      490.0,
                      1250.0,
                      373.0,
                      591.0,
                      191.0,
                      750.0,
                      1559.0,
                      289.0
        ]
    fig, ax = plt.subplots(1, 1, figsize=(15, 7))
    j = 0
    for i in fname:    
        #File metadata information
        with h5py.File(i, "r") as f:
            meta = f["Frame/TheFrame"][()]
            print("Scope:", meta["Model"].decode().strip(), "| S/N:", meta["Serial"].decode().strip(),
                  "| Date:", meta["Date"].decode().strip())
            grp = f["Waveforms"][ch]
            a = dict(grp.attrs)
            raw = grp[f"{ch}Data"][:]

        #Keysight scaling: V = raw * YInc + YOrg ; t = XOrg + i * XInc
        v = raw.astype(np.float64) * a["YInc"] + a["YOrg"]
        t = a["XOrg"] + np.arange(raw.size) * a["XInc"]

        print(f"N = {raw.size}, dt = {a['XInc']:.3e} s (fs = {1/a['XInc']/1e9:.2f} GS/s)")
        print(f"t: {t[0]:.6e} .. {t[-1]:.6e} s  (span {t[-1]-t[0]:.6e} s)")
        print(f"V: min {v.min():.4f}, max {v.max():.4f}, mean {v.mean():.4f}, std {v.std():.4f} V")
        print(f"raw range: {raw.min()} .. {raw.max()}")

        #CSV file
        wv_fname = f"texlium_331_{j+1}.txt"
        np.savetxt(wv_fname, np.column_stack((t, v)), delimiter=" ", header="time_s voltage_V", comments="", fmt="%.9e")
        
        #Plot: full record (decimated min/max envelope) + zoom
        ax.plot(t*1e9+channel_offset_ns[j], v, lw=0.5 , color=hex_colors_mix[j])
        ax.set_title("Waveform")
        ax.set_xlabel("Time (ns)")
        ax.set_ylabel("Voltage (V)"); ax.grid(alpha=.3)
        j=j+1

    plt.tight_layout()
    plt.show()
    #plt.savefig("waveform_plot.png", dpi=130)
