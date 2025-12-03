#!/usr/bin/env python3
"""
Kill any running Streamlit processes
"""

import subprocess
import sys
import os

def kill_streamlit_processes():
    """Kill all Streamlit processes"""
    try:
        if sys.platform == "win32":
            # Windows
            result = subprocess.run(["tasklist", "/FI", "IMAGENAME eq python.exe"], capture_output=True, text=True)
            lines = result.stdout.split('\n')
            pids = []

            for line in lines:
                if 'python.exe' in line and 'streamlit' in line.lower():
                    parts = line.split()
                    if len(parts) > 1:
                        try:
                            pid = int(parts[1])
                            pids.append(pid)
                        except ValueError:
                            pass

            if pids:
                print(f"Found {len(pids)} Streamlit process(es): {pids}")
                for pid in pids:
                    subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
                    print(f"Killed process {pid}")
            else:
                print("No Streamlit processes found running")
        else:
            # Linux/Mac
            result = subprocess.run(["pkill", "-f", "streamlit"], capture_output=True)
            if result.returncode == 0:
                print("Killed Streamlit processes")
            else:
                print("No Streamlit processes found running")

    except Exception as e:
        print(f"Error killing processes: {e}")

if __name__ == "__main__":
    print("Killing any running Streamlit processes...")
    kill_streamlit_processes()
    print("Done!")



