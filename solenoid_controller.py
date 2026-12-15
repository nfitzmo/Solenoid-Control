"""
MAC Solenoid Dynamic Delay Controller
--------------------------------------
- Runs continuous solenoid cycles at a user-specified delay, instead of
  firing just one pulse per Enter press.
- Press SPACE at any time to toggle cycling ON/OFF (no need to press Enter).
- Type a number + Enter to change the cycle delay (seconds).
- Type 'exit' or 'q' + Enter to quit.

Requires: pip install pyserial keyboard

Note: the 'keyboard' library hooks keystrokes globally. On Windows this
normally works without admin rights for a simple hotkey like this. If the
space bar doesn't register, try running your terminal as Administrator.
On macOS/Linux it may require elevated privileges (sudo) or accessibility
permissions.
"""

import serial
import time
import threading
import keyboard

# --- CONFIGURATION ---
SERIAL_PORT = 'COM11'  # Update to match your Arduino port
BAUD_RATE = 9600

# --- SHARED STATE (accessed from multiple threads) ---
state_lock = threading.Lock()
state = {
    "delay_sec": 1.0,   # current cycle delay in seconds
    "running": False,   # whether the solenoid is actively cycling
    "quit": False,
}


def toggle_running():
    """Called from the keyboard hook when SPACE is pressed."""
    with state_lock:
        state["running"] = not state["running"]
        status = "ON" if state["running"] else "OFF"
    print(f"\n[SPACE] Solenoid cycling toggled {status}\n> ", end="", flush=True)


def keyboard_listener():
    """Registers the space bar hotkey and keeps the thread alive until quit."""
    keyboard.add_hotkey('space', toggle_running)
    while True:
        with state_lock:
            if state["quit"]:
                break
        time.sleep(0.1)


def input_listener():
    """Reads delay values / quit commands from the console in the background."""
    print("--- MAC Solenoid Dynamic Delay Controller ---")
    print("Enter a delay duration in seconds (e.g. 0.5, 2, 5) and press Enter.")
    print("Press SPACE at any time to start/stop continuous cycling.")
    print("Type 'exit' or 'q' to quit.\n")

    while True:
        try:
            user_input = input("> ").strip().lower()
        except EOFError:
            break

        if user_input in ('exit', 'q'):
            with state_lock:
                state["quit"] = True
            print("Exiting...")
            break

        if user_input == "":
            continue

        try:
            delay_sec = float(user_input)
            if delay_sec <= 0:
                print("Please enter a positive delay value.")
                continue
            with state_lock:
                state["delay_sec"] = delay_sec
            print(f"-> Cycle delay set to {delay_sec}s. Press SPACE to start/stop cycling.")
        except ValueError:
            print("Invalid entry. Enter a valid number (e.g., 1.5), or 'q' to quit.")


def cycle_loop(arduino):
    """Main loop: keeps pulsing the solenoid repeatedly while 'running' is True."""
    while True:
        with state_lock:
            if state["quit"]:
                break
            running = state["running"]
            delay_sec = state["delay_sec"]

        if not running:
            time.sleep(0.05)  # idle, but stay responsive to toggle/quit
            continue

        delay_ms = int(delay_sec * 1000)
        arduino.write(f"{delay_ms}\n".encode('utf-8'))

        # Wait for this cycle to finish, but poll frequently so that
        # toggling OFF (or quitting) mid-cycle takes effect quickly.
        wait_time = delay_sec * 2 + 0.2
        checked = 0.0
        step = 0.05
        while checked < wait_time:
            with state_lock:
                if state["quit"] or not state["running"]:
                    break
            time.sleep(step)
            checked += step

        while arduino.in_waiting:
            msg = arduino.readline().decode('utf-8').strip()
            if msg:
                print(f"\n   [Arduino]: {msg}\n> ", end="", flush=True)


def main():
    try:
        print(f"Connecting to Arduino on {SERIAL_PORT}...")
        arduino = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)  # give Arduino time to auto-reset on connection
        print("Connected successfully!\n")
    except serial.SerialException:
        print(f"Error: Could not open port {SERIAL_PORT}. Verify connection and port name.")
        return

    kb_thread = threading.Thread(target=keyboard_listener, daemon=True)
    input_thread = threading.Thread(target=input_listener, daemon=True)
    kb_thread.start()
    input_thread.start()

    try:
        cycle_loop(arduino)
    except KeyboardInterrupt:
        with state_lock:
            state["quit"] = True

    arduino.close()
    print("Serial connection closed. Goodbye.")


if __name__ == "__main__":
    main()
