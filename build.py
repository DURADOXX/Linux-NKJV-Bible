import os
import subprocess
import sys

def start_build():
    # Make sure this matches your file name EXACTLY (case sensitive!)
    script_name = "LINUX BIBLE.py" 
    data_file = "NKJV.xml"

    # Check for files before starting
    if not os.path.exists(script_name):
        print(f"Error: Could not find '{script_name}'")
        return

    build_command = [
        "pyinstaller",
        "--onefile",
        "--windowed",
        f"--add-data={data_file}:.", 
        "--name", "LinuxBible",
        "--clean",
        script_name  # Subprocess handles the space correctly here
    ]

    print(f"--- Building: {script_name} ---")
    subprocess.run(build_command)

if __name__ == "__main__":
    start_build()
