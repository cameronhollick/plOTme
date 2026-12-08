# -*- coding: utf-8 -*-
"""
Created on Wed Nov 18 12:55:27 2026

@author: mh2656
"""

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
print("Welcome to MIP for MS1!")
print()
print("Please select your data folder.")
print()
   
# Load in files
csv_path = fd.askdirectory(title="Select Folder")
csv_files = [f for f in os.listdir(csv_path) if f.endswith('.csv')]
   
# Set desired m/z range
min_mz = input("Enter the minimum m/z you would like to look at: ")
min_mz = float(min_mz)
max_mz = input("Enter the maximum m/z you would like to look at: ")
max_mz = float(max_mz)
print()

# Load in files
for csv in csv_files:
    with open(os.path.join(csv_path, csv)) as file:
        df = pd.read_csv(os.path.join(csv_path, csv), skiprows=7, sep=",")
        df = df[(df["Mass"] >= min_mz) & (df["Mass"] <= max_mz)].reset_index(drop=True)
        high = df["Intensity"].max()
        df["Relative Intensity"] = df["Intensity"] / high * 100
        df = df.drop("Intensity", axis=1)
    
        # Create plotting loop
        for i in tqdm(range(0, 100), desc = "Processing..."):

################## Table of intensities ##################
            
            # Define axes and detect peaks
            fig, ax = plt.subplots()
            x = df["Mass"]
            y = df["Relative Intensity"]
            peaks = find_peaks(y, height=y.max() * 0.005, distance=5) # 0.005 for MS1, 0.05 for MS2

            # Manipulate peak indices
            peak_indices = peaks[:1]
            peak_indices = [*peak_indices]
            peak_indices = peak_indices.pop()
            
            # Find matching entries in filtered data frame
            df_mono = df.filter(items = peak_indices, axis = 0)
            df_mono["Mass"] = df_mono["Mass"].round(decimals=4)
            df_mono["Relative Intensity"] = df_mono["Relative Intensity"].round(decimals=2)
            
            # Create table of intensities
            fig,ax = render_mpl_table(df_mono, header_columns=0, col_width=3.0)
            plt.savefig(os.path.join(csv_path, "temp.png"), bbox_inches = "tight")
            plt.close()
            
########################## MS1 ##########################
            
            # Define axes and detect peaks
            fig, ax = plt.subplots()
            x = df["Mass"]
            y = df["Relative Intensity"]
            peaks, _ = find_peaks(y, height=y.max() * 0.005, distance=5) # 0.005 for MS1, 0.05 for MS2
            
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
                xy = (0.96, 0.96), # change alignment in top-right corner as appropriate
                xycoords="axes fraction",
                box_alignment=(1,1),
                frameon=False
                )
            ax.add_artist(ab)
            
            # Save files
            no_csv = csv.replace(".csv","")
            save_name = no_csv + ".png"
            saved = plt.savefig(os.path.join(csv_path, save_name), bbox_inches = 'tight', dpi=300)
            plt.close()

# Confirm things are finished            
print()
print()
print("All done!")