"""Redraw figure files using the saved CSV rows; no simulation or data edits."""
import csv
from pathlib import Path
import numpy as np
from plots import make_plots
from boundary_plots import plot_boundaries

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'results/final/261028_three_herbal_models'

def load(name):
    with (OUT/name).open(newline='') as f:
        rows=list(csv.DictReader(f))
    for row in rows:
        for key,value in row.items():
            if value in ('True','False'): row[key]=value=='True'
            elif key not in ('case','winner'): row[key]=float(value)
    return rows

def main():
    doses=load('dose_grid.csv'); choices=load('choice_grid.csv'); grid=load('compensation_noise_grid.csv')
    assert len(doses)==603 and len(choices)==1203 and len(grid)==36663
    make_plots(doses,choices,OUT)
    plot_boundaries(np.linspace(0,2,101),np.linspace(0,.6,121),grid,OUT)

if __name__=='__main__':main()
