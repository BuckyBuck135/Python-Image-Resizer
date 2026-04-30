Image Resizer is a simple Python script that can batch resize and compresse images based on customizable settings.

## Setup (one-time):

Install Python from python.org if you don't have it
Install Pillow: Open Command Prompt and run:

```bash
pip install Pillow
```

## Usage:

Save the script somewhere convenient (e.g., C:\ImageResizer\)
In the same location, create a folder called input_images
Put all your images in the input_images folder
Double-click image_resizer.py to run it
Resized images will be saved in a new resized_images folder

## Customization 
Edit these values at the top of the script:

MAX_WIDTH / MAX_HEIGHT: Maximum dimensions (default: 1920x1080)
QUALITY: Compression quality 1-100 (default: 85)
INPUT_FOLDER / OUTPUT_FOLDER: Change folder names if needed