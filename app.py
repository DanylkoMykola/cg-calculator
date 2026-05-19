import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from dataclasses import dataclass

@dataclass
class WingPanel:
    root_chord: float
    tip_chord: float
    span: float
    sweep_le_deg: float
    y_start: float = 0.0
    x_le_start: float = 0.0

    @property
    def area(self):
        return (self.root_chord + self.tip_chord) / 2 * self.span

    @property
    def taper_ratio(self):
        return self.tip_chord / self.root_chord

    @property
    def mac(self):
        # Mean Aerodynamic Chord
        t = self.taper_ratio
        return (2/3) * self.root_chord * (1 + t + t**2) / (1 + t)

    @property
    def mac_y(self):
        # Spanwise position of MAC from panel root
        t = self.taper_ratio
        return (self.span / 3) * (1 + 2*t) / (1 + t)

    @property
    def sweep_le_rad(self):
        return np.radians(self.sweep_le_deg)

    @property
    def mac_x_le(self):
        # X-position of MAC leading edge relative to panel root LE
        return self.mac_y * np.tan(self.sweep_le_rad)

    def get_ac_global(self):
        # Global Aerodynamic Center (X, Y)
        # AC is assumed at 25% of MAC
        ac_x = self.x_le_start + self.mac_x_le + 0.25 * self.mac
        ac_y = self.y_start + self.mac_y
        return ac_x, ac_y

st.set_page_config(page_title="UAV CG Calculator", layout="wide")

st.title("🛩️ Multi-Panel UAV CG Calculator")
st.markdown("""
Calculate the Aerodynamic Center (AC) and Recommended Center of Gravity (CG) 
for a wing with 3 distinct panels.
""")

# --- Sidebar Inputs ---
st.sidebar.header("Wing Geometry")

# Panel 1 (Root)
st.sidebar.subheader("Panel 1 (Root)")
p1_root = st.sidebar.number_input("Root Chord (mm)", value=300.0, min_value=1.0)
p1_tip = st.sidebar.number_input("Tip Chord 1 (mm)", value=250.0, min_value=1.0)
p1_span = st.sidebar.number_input("Span 1 (mm)", value=400.0, min_value=1.0)
p1_sweep = st.sidebar.number_input("LE Sweep 1 (deg)", value=0.0)

# Panel 2 (Mid)
st.sidebar.subheader("Panel 2 (Mid)")
p2_tip = st.sidebar.number_input("Tip Chord 2 (mm)", value=200.0, min_value=1.0)
p2_span = st.sidebar.number_input("Span 2 (mm)", value=300.0, min_value=1.0)
p2_sweep = st.sidebar.number_input("LE Sweep 2 (deg)", value=10.0)

# Panel 3 (Tip)
st.sidebar.subheader("Panel 3 (Tip)")
p3_tip = st.sidebar.number_input("Tip Chord 3 (mm)", value=120.0, min_value=1.0)
p3_span = st.sidebar.number_input("Span 3 (mm)", value=300.0, min_value=1.0)
p3_sweep = st.sidebar.number_input("LE Sweep 3 (deg)", value=25.0)

st.sidebar.header("Calculation Settings")
static_margin = st.sidebar.slider("Static Margin (%)", 5, 25, 10) / 100.0

# --- Calculation Logic ---
# Panel 1
panel1 = WingPanel(p1_root, p1_tip, p1_span, p1_sweep, y_start=0, x_le_start=0)

# Panel 2 starts where Panel 1 ends
p2_x_le_start = panel1.x_le_start + panel1.span * np.tan(panel1.sweep_le_rad)
panel2 = WingPanel(p1_tip, p2_tip, p2_span, p2_sweep, y_start=panel1.span, x_le_start=p2_x_le_start)

# Panel 3 starts where Panel 2 ends
p3_x_le_start = panel2.x_le_start + panel2.span * np.tan(panel2.sweep_le_rad)
panel3 = WingPanel(p2_tip, p3_tip, p3_span, p3_sweep, y_start=panel2.y_start + panel2.span, x_le_start=p3_x_le_start)

panels = [panel1, panel2, panel3]

# Total Calculations
total_area = sum(p.area for p in panels)
sum_ac_x_area = sum(p.get_ac_global()[0] * p.area for p in panels)
total_ac_x = sum_ac_x_area / total_area

# Calculate Wing MAC (Area weighted average of panel MACs)
total_mac = sum(p.mac * p.area for p in panels) / total_area

# Calculate CG based on Static Margin
# CG = AC - StaticMargin * MAC
recommended_cg = total_ac_x - (static_margin * total_mac)

# --- Display Results ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Wing Area", f"{total_area/1000:.1f} cm²")
col2.metric("Wing MAC", f"{total_mac:.1f} mm")
col3.metric("Aerodynamic Center (X)", f"{total_ac_x:.1f} mm")
col4.metric("Recommended CG (X)", f"{recommended_cg:.1f} mm")

# --- Visualization ---
fig, ax = plt.subplots(figsize=(10, 6))

# Helper to plot panel
def plot_panel(p, ax, color='blue', alpha=0.3):
    # Root LE, Tip LE, Tip TE, Root TE
    x = [p.x_le_start, 
         p.x_le_start + p.span * np.tan(p.sweep_le_rad),
         p.x_le_start + p.span * np.tan(p.sweep_le_rad) + p.tip_chord,
         p.x_le_start + p.root_chord]
    y = [p.y_start, p.y_start + p.span, p.y_start + p.span, p.y_start]
    
    # Mirror for left wing
    y_mirror = [-val for val in y]
    
    ax.fill(x, y, color=color, alpha=alpha, label="Wing Panels" if p == panels[0] else "")
    ax.fill(x, y_mirror, color=color, alpha=alpha)
    ax.plot(x + [x[0]], y + [y[0]], color='black', linewidth=1)
    ax.plot(x + [x[0]], y_mirror + [y_mirror[0]], color='black', linewidth=1)

# Plot all panels
for p in panels:
    plot_panel(p, ax)

# Plot AC and CG markers
ax.scatter([total_ac_x], [0], color='red', s=100, label='Aerodynamic Center (AC)', marker='+', zorder=5)
ax.scatter([recommended_cg], [0], color='green', s=100, label='Recommended CG', marker='o', zorder=5)

# Plot MAC line (at the weighted spanwise position)
# Find spanwise centroid of area for visualization
mac_y_total = sum(p.get_ac_global()[1] * p.area for p in panels) / total_area
ax.plot([total_ac_x - 0.25*total_mac, total_ac_x + 0.75*total_mac], [mac_y_total, mac_y_total], 
        'k--', label='Wing MAC', linewidth=2)

ax.set_xlabel("X (mm) - Longitudinal")
ax.set_ylabel("Y (mm) - Spanwise")
ax.set_title("Wing Geometry & Reference Points")
ax.invert_yaxis() # Leading edge at top
ax.axis('equal')
ax.grid(True, linestyle=':', alpha=0.6)
ax.legend()

st.pyplot(fig)

st.info("""
**Note:** X=0 is the leading edge of the root chord. 
The Aerodynamic Center is calculated at 25% of the Mean Aerodynamic Chord (MAC).
The recommended CG includes the user-defined static margin.
""")
