from PIL import Image, ImageDraw, ImageFont
import os

def create_favicon():
    # Size
    size = (256, 256)
    
    # Colors
    bg_color = (10, 10, 26)  # Dark blue/black #0a0a1a
    primary_color = (0, 212, 255)  # Cyan #00d4ff
    secondary_color = (0, 255, 136) # Green #00ff88
    
    # Create image
    img = Image.new('RGBA', size, (0, 0, 0, 0)) # Transparent bg
    draw = ImageDraw.Draw(img)
    
    # Draw Background circle (optional, let's keep it clean)
    # draw.ellipse([10, 10, 246, 246], fill=bg_color)
    
    # Draw Shield/Globe shape
    margin = 20
    draw.ellipse([margin, margin, size[0]-margin, size[1]-margin], outline=primary_color, width=20)
    
    # Draw inner dot/node
    center = size[0] // 2
    radius = 50
    draw.ellipse([center-radius, center-radius, center+radius, center+radius], fill=secondary_color)
    
    # Save as ICO
    # Ensure static directory exists
    static_dir = os.path.join(os.path.dirname(__file__), 'static')
    if not os.path.exists(static_dir):
        os.makedirs(static_dir)
        
    output_path = os.path.join(static_dir, 'favicon.ico')
    img.save(output_path, format='ICO', sizes=[(256, 256), (64, 64), (32, 32), (16, 16)])
    print(f"Favicon saved to {output_path}")

if __name__ == "__main__":
    create_favicon()
