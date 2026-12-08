# Import packages
from tkinter import filedialog as fd
import pandas as pd
import os
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
from tqdm import tqdm
from scipy.signal import find_peaks
from render_mpl_table import render_mpl_table

# Check data folder
print("Welcome to FLASC for MS2!")
print()
print("Please select your data folder.")
print()
   
# Load in files
csv_path = fd.askdirectory(title="Select Folder")
csv_files = [f for f in os.listdir(csv_path) if f.endswith('.csv')]

# Load in files
for csv in csv_files:
    with open(os.path.join(csv_path, csv)) as file:
        df = pd.read_csv(os.path.join(csv_path, csv), skiprows=7, sep=",")
        high = df["Intensity"].max()
        df["Relative Intensity"] = df["Intensity"] / high * 100
        df = df.drop("Intensity", axis=1)
        df_round = df
        df_round["Mass"] = df_round["Mass"].round(decimals=4)
        df_round["Relative Intensity"] = df_round["Relative Intensity"].round(decimals=4)
        df_round = df_round[df_round["Relative Intensity"] > 5]
    
        # Create plotting loop
        for i in tqdm(range(0, 100), desc = "Processing..."):
            
            # Create table of intensities
            fig, ax = render_mpl_table(df_round, header_columns=0, col_width=3.0)
            table_path = fig.savefig(os.path.join(csv_path, "temp.png"), bbox_inches = "tight")
            plt.close()
            
            # Define axes
            fig, ax = plt.subplots()
            x = df["Mass"]
            y = df["Relative Intensity"]
            
            # Detect peaks
            peaks, _ = find_peaks(y, height=y.max() * 0.05, distance=5) # 0.005 for MS1, 0.05 for MS2
        
            # Add graph features
            ax.plot(x,y)
            ax.set_xlabel("m/z")
            ax.set_ylabel("Relative Intensity")
            ax.set_ylim(0, y.max() * 1.20)
            
            # Label peaks
            for idx in peaks:
                ax.annotate(
                "{:.4f}".format(x[idx]),
                xy=(x[idx], y[idx]),
                xytext=(0,5),
                textcoords="offset points",
                ha="center",
                fontsize=7,
                rotation=90
                )
            
            # Overlay table of intensities
            img = mpimg.imread(os.path.join(csv_path, "temp.png"))
            imagebox = OffsetImage(img, zoom=0.2) # change zoom as appropriate
            ab = AnnotationBbox(
                imagebox,
                xy = (0.45, 0.96), # change alignment in top-left corner as appropriate
                xycoords="axes fraction",
                box_alignment=(1,1),
                frameon=False
                )
            ax.add_artist(ab)
        
            # Save files
            no_csv = csv.replace(".csv","")
            save_name = no_csv + ".png"
            saved = plt.savefig(os.path.join(csv_path, save_name), bbox_inches = 'tight')
            
            # Free up memory
            plt.close()
            
# Confirm things are finished 
os.remove(os.path.join(csv_path, "temp.png"))            
print()
print()
print("All done!")