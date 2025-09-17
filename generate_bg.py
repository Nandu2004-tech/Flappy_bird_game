from PIL import Image, ImageDraw

# Create assets folder if not exists
import os
os.makedirs("assets", exist_ok=True)

# Day background (light blue sky)
day = Image.new("RGB", (800, 600), (135, 206, 250))  # Sky blue
draw = ImageDraw.Draw(day)
draw.rectangle([0, 500, 800, 600], fill=(34, 139, 34))  # Green ground
day.save("assets/background-day.png")

# Night background (dark blue sky)
night = Image.new("RGB", (800, 600), (25, 25, 112))  # Midnight blue
draw = ImageDraw.Draw(night)
draw.rectangle([0, 500, 800, 600], fill=(0, 100, 0))  # Dark green ground
night.save("assets/background-night.png")

print("✅ Background images created in assets folder!")
