import subprocess
import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Check if yfinance is installed
result = subprocess.run([sys.executable, '-m', 'pip', 'show', 'yfinance'], 
                       capture_output=True, text=True)

if result.returncode != 0:
    print("yfinance is not installed. Installing now...")
    print("This may take a few minutes. Please wait...\n")
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'yfinance'])
    print("\n✓ yfinance installed successfully!")
else:
    print("✓ yfinance is already installed!")
    print(result.stdout)

# Update requirements.txt
print("\nUpdating requirements.txt...")
freeze_result = subprocess.run([sys.executable, '-m', 'pip', 'freeze'], 
                              capture_output=True, text=True)

with open('requirements.txt', 'w') as f:
    f.write(freeze_result.stdout)

print("✓ requirements.txt updated!")
print("\nAll packages installed successfully!")

