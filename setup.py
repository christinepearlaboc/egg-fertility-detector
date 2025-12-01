"""
Simple setup script for the Egg Fertility Detection Django application.
Run this after installing requirements.txt
"""
import os
import subprocess
import sys

def run_command(command, description):
    """Run a command and print status"""
    print(f"\n{description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed: {e}")
        print(f"Output: {e.output}")
        return False

def main():
    print("=== Egg Fertility Detection Setup ===")
    
    # Check if we're in the right directory
    if not os.path.exists('manage.py'):
        print("Error: Please run this script from the Django project root directory")
        return False
    
    # Run migrations
    print("\n1. Creating database migrations...")
    if not run_command("python manage.py makemigrations", "Creating migrations"):
        return False
    
    print("\n2. Applying database migrations...")
    if not run_command("python manage.py migrate", "Applying migrations"):
        return False
    
    # Create superuser (optional)
    print("\n3. You can create a superuser account for admin access:")
    print("Run: python manage.py createsuperuser")
    
    # Create media directories
    print("\n4. Creating media directories...")
    os.makedirs('media/egg_images', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    print("✓ Media directories created")
    
    print("\n=== Setup Complete ===")
    print("To start the development server:")
    print("python manage.py runserver")
    print("\nThen visit: http://127.0.0.1:8000")
    
    return True

if __name__ == "__main__":
    main()