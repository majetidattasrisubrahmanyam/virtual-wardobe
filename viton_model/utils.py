import os
import numpy as np
import cv2
from PIL import Image, ImageDraw
import logging
import torch
import random

logger = logging.getLogger(__name__)

def load_image(image_path):
    """
    Load an image from a file path
    
    Args:
        image_path: Path to the image file
        
    Returns:
        PIL Image object
    """
    logger.info(f"Loading image: {image_path}")
    try:
        return Image.open(image_path).convert('RGB')
    except Exception as e:
        logger.error(f"Error loading image {image_path}: {str(e)}")
        raise

def resize_image(image, target_size=(256, 192)):
    """
    Resize an image to the target size
    
    Args:
        image: PIL Image object
        target_size: Tuple of (height, width)
        
    Returns:
        Resized PIL Image object
    """
    logger.info(f"Resizing image to {target_size}")
    return image.resize((target_size[1], target_size[0]), Image.BILINEAR)

def image_to_tensor(image):
    """
    Convert a PIL Image to a PyTorch tensor
    
    Args:
        image: PIL Image object
        
    Returns:
        PyTorch tensor
    """
    # Convert PIL image to numpy array
    img_np = np.array(image) / 255.0
    
    # Convert to tensor with shape [1, 3, H, W]
    img_tensor = torch.from_numpy(img_np).float().permute(2, 0, 1).unsqueeze(0)
    
    # Normalize to [-1, 1]
    img_tensor = img_tensor * 2 - 1
    
    return img_tensor

def tensor_to_image(tensor):
    """
    Convert a PyTorch tensor to a PIL Image
    
    Args:
        tensor: PyTorch tensor with shape [1, 3, H, W]
        
    Returns:
        PIL Image object
    """
    # Denormalize from [-1, 1] to [0, 1]
    img_np = ((tensor[0].permute(1, 2, 0).cpu().numpy() + 1) / 2.0 * 255).astype(np.uint8)
    
    # Convert to PIL Image
    return Image.fromarray(img_np)

def generate_result_image(output_path):
    """
    Generate a sample result image (for demonstration purposes only)
    In a real implementation, this would be replaced with actual model output
    
    Args:
        output_path: Path to save the output image
        
    Returns:
        Path to the saved image
    """
    logger.info(f"Generating sample result image: {output_path}")
    
    # Create a sample image
    width, height = 192, 256
    result_image = Image.new('RGB', (width, height), color=(0, 0, 0))
    draw = ImageDraw.Draw(result_image)
    
    # Draw a simple figure (this is just for demonstration)
    draw.rectangle([20, 50, width-20, height-50], outline=(255, 255, 255), width=2)
    draw.ellipse([40, 70, width-40, 130], outline=(255, 255, 255), width=2)
    
    # Draw a different color for each run to simulate different results
    r = random.randint(50, 200)
    g = random.randint(50, 200)
    b = random.randint(50, 200)
    draw.rectangle([40, 150, width-40, height-70], fill=(r, g, b), outline=(255, 255, 255), width=2)
    
    # Save the image
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    result_image.save(output_path)
    
    return output_path

def extract_person_mask(image_path):
    """
    Extract a binary mask of the person in the image
    In a real implementation, this would use a human parsing model
    
    Args:
        image_path: Path to the person image
        
    Returns:
        Binary mask as numpy array
    """
    logger.info(f"Extracting person mask from: {image_path}")
    
    # In a real implementation, we would use a segmentation model
    # For this demonstration, we'll create a simple mask
    
    # Load the image
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"Could not load image: {image_path}")
    
    # Create a simple mask (in reality, this would be from a segmentation model)
    height, width = image.shape[:2]
    mask = np.zeros((height, width), dtype=np.uint8)
    
    # Create an elliptical mask in the center of the image
    center_x, center_y = width // 2, height // 2
    axes_length = (width // 3, height // 2)
    cv2.ellipse(mask, (center_x, center_y), axes_length, 0, 0, 360, 255, -1)
    
    return mask
