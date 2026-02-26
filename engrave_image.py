#!/usr/bin/env python3

# ================================================================
# Smart Raster Laser Engine – Auto Defaults + Custom Tweaks + Cheat Sheet
# Creality Ender-3 S1 Pro (1.6W)
# Features:
# - Auto photo/text detection
# - Auto defaults per mode
# - Optional custom tweaks with cheat sheet
# - Exponential ramp for photos
# - Linear ramp for text/logo
# - Multi-pass engraving
# - Variable feedrate, overscan, preview
# ================================================================

from PIL import Image, ImageStat
import sys

# -------------------------------
# User Inputs
# -------------------------------
infile_path = input("Input image file (PNG/JPG): ").strip()
outfile_path = input("Output G-code file: ").strip()
preview_path = input("Optional preview image output (leave blank to skip): ").strip()

mode_input = input("Select mode: photo (p) or text/logo (t, default auto detect): ").strip().lower()

# -------------------------------
# Load Image
# -------------------------------
try:
    img = Image.open(infile_path).convert("L")
except Exception as e:
    print("Error loading image:", e)
    sys.exit(1)

orig_width, orig_height = img.size

# -------------------------------
# Auto-detect text vs photo
# -------------------------------
stat = ImageStat.Stat(img)
min_val, max_val = stat.extrema[0]
contrast = max_val - min_val
mean_brightness = stat.mean[0]

if mode_input == 'p':
    mode = 'g'
elif mode_input == 't':
    mode = 'd'
else:
    if contrast > 200 and (mean_brightness < 50 or mean_brightness > 200):
        mode = 'd'
        print("Detected line art / text → using dithering mode")
    else:
        mode = 'g'
        print("Detected photo / gradient → using grayscale mode")

# -------------------------------
# Auto defaults per mode
# -------------------------------
if mode == 'g':
    # PHOTO
    x_step = 0.1
    y_step = 0.08
    gamma = 0.85
    feedrate_base = 1000
    S_max = 950
    num_passes = 3
    reduce_power_per_pass = True
    gamma_ramp = 2.5
else:
    # TEXT / LOGO
    x_step = 0.1
    y_step = 0.1
    gamma = 1.0
    feedrate_base = 1000
    S_max = 950
    num_passes = 1
    reduce_power_per_pass = True
    gamma_ramp = None

S_min = 0
travel_feedrate = 3000
overscan_px = 1

# -------------------------------
# Optional custom tweaks + Cheat Sheet
# -------------------------------
print("\n--- Optional custom tweaks ---")
print("Cheat Sheet: Recommended ranges for Ender-3 S1 Pro 1.6W laser on wood")
print("--------------------------------------------------------------")
print("Horizontal step (mm per pixel): 0.08–0.10 (smaller = finer detail, slower)")
print("Vertical step (mm per row):     0.08–0.10 (smaller = smoother shading, slower)")
print("Gamma correction:               0.7–0.9 for photos, 1.0 for text/logos")
print("Base feedrate (mm/min):         800–1200 (higher = faster, lighter engraving)")
print("Maximum laser power (S_max):    800–1000 (higher = darker, slower for thick engraving)")
print("Number of passes:               1–3 (photos benefit from multiple passes; text usually 1)")
print("Photo exponential ramp gamma:   1.5–3.0 (higher = more contrast on highlights/shadows)")
print("--------------------------------------------------------------\n")

def ask_override(name, default, conv=float):
    ans = input(f"{name} (default {default}): ").strip()
    return conv(ans) if ans else default

x_step = ask_override("Horizontal step (mm per pixel)", x_step)
y_step = ask_override("Vertical step (mm per row)", y_step)
gamma = ask_override("Gamma correction", gamma)
feedrate_base = ask_override("Base engraving feedrate", feedrate_base, int)
S_max = ask_override("Maximum laser power", S_max, int)
num_passes = ask_override("Number of passes", num_passes, int)
if mode == 'g':
    gamma_ramp = ask_override("Photo exponential ramp gamma", gamma_ramp)

# -------------------------------
# Calculate target pixels
# -------------------------------
desired_width_mm = 190.0
target_width_px = int(desired_width_mm / x_step)
scale_ratio = target_width_px / orig_width
target_height_px = int(orig_height * scale_ratio)
img = img.resize((target_width_px, target_height_px), Image.LANCZOS)
width, height = img.size

print(f"\nHorizontal step: {x_step:.4f} mm")
print(f"Vertical step:   {y_step:.4f} mm")
print(f"Final size: {width*x_step:.2f}mm x {height*y_step:.2f}mm")
print(f"Mode: {'Photo' if mode=='g' else 'Text/Logo'}, Passes: {num_passes}, S_max: {S_max}\n")

# -------------------------------
# Prepare pixels
# -------------------------------
pixels = list(img.getdata())
pixels = [pixels[i*width:(i+1)*width] for i in range(height)]

# Auto contrast
flat_pixels = [p for row in pixels for p in row]
min_p, max_p = min(flat_pixels), max(flat_pixels)
if max_p > min_p:
    for y in range(height):
        for x in range(width):
            pixels[y][x] = int((pixels[y][x]-min_p)*255/(max_p-min_p))

# Gamma
for y in range(height):
    for x in range(width):
        val = pixels[y][x]/255
        pixels[y][x] = int((val**gamma)*255)

# Optional dithering for text
if mode=="d":
    for y in range(height):
        for x in range(width):
            old = pixels[y][x]
            new = 0 if old<128 else 255
            error = old-new
            pixels[y][x] = new
            if x+1<width: pixels[y][x+1]+=error*7/16
            if y+1<height and x>0: pixels[y+1][x-1]+=error*3/16
            if y+1<height: pixels[y+1][x]+=error*5/16
            if y+1<height and x+1<width: pixels[y+1][x+1]+=error*1/16

# Map pixel to laser power
def map_pixel(val):
    val = max(0,min(255,int(val)))
    if val>=255: return 0
    if mode=="d": return S_max if val==0 else 0
    return int(S_min + (255-val)/255*(S_max-S_min))

mapped_pixels = [[map_pixel(p) for p in row] for row in pixels]

# Preview
if preview_path:
    if not preview_path.lower().endswith((".png",".jpg",".jpeg",".bmp",".tiff")):
        preview_path += ".png"
    preview_img = Image.new("L",(width,height))
    for y in range(height):
        for x in range(width):
            preview_img.putpixel((x,y), 255-int(mapped_pixels[y][x]*255/S_max))
    preview_img.save(preview_path)
    print(f"Preview saved: {preview_path}")

# -------------------------------
# Generate G-code
# -------------------------------
with open(outfile_path,"w") as f:
    f.write("G90\nM5\n")

    # Build pass table
    pass_powers = []
    if reduce_power_per_pass:
        if mode=='g':
            if num_passes==1:
                pass_powers = [S_max]
            else:
                pass_powers = [int(S_max*((i/max(num_passes-1,1))**gamma_ramp)) for i in range(num_passes)]
                pass_powers[0] = max(pass_powers[0], int(S_max*0.05))
        else:
            if num_passes==1:
                pass_powers = [S_max]
            else:
                pass_powers = [int(S_max*(0.5+0.5*i/(num_passes-1))) for i in range(num_passes)]
    else:
        pass_powers = [S_max]*num_passes

    for pass_num, S_pass in enumerate(pass_powers):
        print(f"Pass {pass_num+1}/{num_passes} with S_max={S_pass}")
        found_first_print=False

        for y in range(height):
            row = mapped_pixels[y]
            if not found_first_print and max(row)==0: continue
            found_first_print=True

            try:
                first_x = max(next(i for i,val in enumerate(row) if val>0)-overscan_px,0)
                last_x = min(len(row)-1-next(i for i,val in enumerate(reversed(row)) if val>0)+overscan_px,width-1)
            except StopIteration:
                continue

            y_pos = y*y_step
            x_range = range(first_x,last_x+1) if y%2==0 else range(last_x,first_x-1,-1)
            start_x = (width-1-x_range[0])*x_step

            f.write("M5\n")
            f.write(f"G0 X{start_x:.3f} Y{y_pos:.3f} F{travel_feedrate}\n")
            laser_on=False

            for x in x_range:
                s=int(row[x]*(S_pass/S_max))
                x_pos=(width-1-x)*x_step
                if s>0:
                    var_feed=feedrate_base*(1-(s/S_pass)*0.4)
                    if not laser_on: f.write("M3\n"); laser_on=True
                    f.write(f"G1 X{x_pos:.3f} Y{y_pos:.3f} S{s} F{var_feed:.0f}\n")
                else:
                    if laser_on: f.write("M5\n"); laser_on=False
                    f.write(f"G0 X{x_pos:.3f} Y{y_pos:.3f} F{travel_feedrate}\n")
            if laser_on: f.write("M5\n")
        f.write(f"G0 Z5.0 F{travel_feedrate}\nM5\n")

print("Auto-configured professional G-code generated successfully.")
