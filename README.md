```text
Here's an example run:  

# python3 engrave_image.py   
Input image file (PNG/JPG): Marshall.png  
Output G-code file: Marshall.gcode  
Optional preview image output (leave blank to skip):   <return>  
Select mode: photo (p) or text/logo (t, default auto detect):   <return>  
Detected line art / text → using dithering mode  

--- Optional custom tweaks ---  
Cheat Sheet: Recommended ranges for Ender-3 S1 Pro 1.6W laser on wood  
--------------------------------------------------------------  
Horizontal step (mm per pixel): 0.08–0.10 (smaller = finer detail, slower)  
Vertical step (mm per row):     0.08–0.10 (smaller = smoother shading, slower)  
Gamma correction:               0.7–0.9 for photos, 1.0 for text/logos  
Base feedrate (mm/min):         800–1200 (higher = faster, lighter engraving)  
Maximum laser power (S_max):    800–1000 (higher = darker, slower for thick engraving)  
Number of passes:               1–3 (photos benefit from multiple passes; text usually 1)  
Photo exponential ramp gamma:   1.5–3.0 (higher = more contrast on highlights/shadows)  
--------------------------------------------------------------  
  
Horizontal step (mm per pixel) (default 0.1):   <return>  
Vertical step (mm per row) (default 0.1):   <return>  
Gamma correction (default 1.0):   <return>  
Base engraving feedrate (default 1000):   <return>  
Maximum laser power (default 950):   <return>  
Number of passes (default 1):   <return>  
  
Horizontal step: 0.1000 mm  
Vertical step:   0.1000 mm  
Final size: 190.00mm x 135.70mm  
Mode: Text/Logo, Passes: 1, S_max: 950  

  
Pass 1/1 with S_max=950
Auto-configured professional G-code generated successfully.
