#!/usr/bin/env python3
"""
Launcher script for Split-Plot Experimental Design GUI

Run this script to start the GUI application for creating
customizable split-plot experimental designs.
"""

try:
    from splitplot_gui import main

    if __name__ == "__main__":
        print("Starting Split-Plot Experimental Design GUI...")
        print("=" * 50)
        print("Features available:")
        print("• Customize hormone treatments and colors")
        print("• Adjust temperature levels and values")
        print("• Set number of replications")
        print("• Modify distance between groups")
        print("• Live preview of experimental design")
        print("• Save high-resolution images")
        print("• Export layout data as CSV")
        print("• Save/load settings as JSON")
        print("=" * 50)

        main()

except ImportError as e:
    print(f"Error importing GUI module: {e}")
    print("Please make sure all required packages are installed:")
    print("- tkinter (usually comes with Python)")
    print("- matplotlib")
    print("- pandas")
    print("- numpy")
    print("\nInstall missing packages with:")
    print("pip install matplotlib pandas numpy")

except Exception as e:
    print(f"Error starting GUI: {e}")
    import traceback

    traceback.print_exc()
