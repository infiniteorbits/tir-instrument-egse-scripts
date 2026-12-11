from tkinter import Tk
from tkinter import ttk
import tkinter as tk
from tkinter.messagebox import askyesno, showinfo
from tkinter import simpledialog
from tkinter import StringVar, OptionMenu, Button, Label, Frame, BOTH
import logging
import code
import sys
logger = logging.getLogger(__name__)



def show_info(information):
    """
    Provide information to the user.

    """
    root = Tk()
    root.withdraw()  # Hide the root window
    root.attributes("-topmost", True)  # Make the root window always on top
    logger.info("[SHOW INFO] " + information)
    answer = showinfo(title="Confirmation", message=information)
    root.destroy()  # Destroy the root window after the dialog is closed

def query_yes_no(question, default="no"):
    """
    Ask a yes/no question via raw_input() and return their answer.

    The "answer" return value is True for "yes" or False for "no".
    """
    root = Tk()
    root.withdraw()  # Hide the root window
    root.attributes("-topmost", True)  # Make the root window always on top
    logger.info("[MANUAL INTERVENTION] " + question)
    answer = askyesno(title="Confirmation", message=question)
    logger.info("yes" if answer else "no")
    root.destroy()  # Destroy the root window after the dialog is closed
    return answer


def ask_for_input(question, input_type=str):
    """
    Pop up a GUI asking for an input value and return their answer.
    """
    root = Tk()
    root.withdraw()  # Hide the root window
    root.attributes("-topmost", True)  # Make the root window always on top

    if input_type is str:
        answer = simpledialog.askstring("Input", question)
    elif input_type is int:
        answer = simpledialog.askinteger("Input", question)
    elif input_type is float:
        answer = simpledialog.askfloat("Input", question)
    else:
        raise ValueError(f"Unsupported input_type: {input_type}")

    root.destroy()  # Destroy the root window after the dialog is closed
    return answer


def ask_for_choice(question, options: list[str]) -> str:
    """
    Pop up a GUI asking for a choice from a dropdown list and return their answer.
    """

    if not options:
        raise ValueError("No options provided")

    if not isinstance(options, list) or not all(
        isinstance(option, str) for option in options
    ):
        raise TypeError("Options must be a list of strings")

    root = Tk()
    root.title("")
    root.attributes("-topmost", True)  # Make the root window always on top
    root.resizable(False, False)  # Make the window not resizable

    frame = Frame(root)
    frame.pack(fill=BOTH, expand=True)
    frame.pack_propagate(True)

    label = Label(frame,font=("Helvetica", 12), text=question,wraplength=250)
    label.pack(pady=5, padx=10)

    answer = StringVar(root)
    answer.set(options[0])  # default value

    option_menu = OptionMenu(frame, answer, *options)
    option_menu.pack(pady=5,padx=10)

    def on_ok():
        root.quit()

    button_ok = Button(frame, text="OK", command=on_ok)
    button_ok.pack(side="bottom", anchor="s",pady=5,padx=10)

    # Center the window on the screen
    root.update_idletasks()  # Update the window to get the correct dimensions
    window_width = root.winfo_width()
    window_height = root.winfo_height()
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    position_top = int(screen_height / 2 - window_height / 2)
    position_right = int(screen_width / 2 - window_width / 2)
    root.geometry(f"{window_width}x{window_height}+{position_right}+{position_top}")

    root.mainloop()

    chosen_option = answer.get()
    root.destroy()  # Destroy the root window after the dialog is closed
    return chosen_option

def ask_for_text(prompt : str ="Enter text:") -> str:
    def on_submit():
        nonlocal user_input
        user_input = text_box.get("1.0", tk.END).strip()
        root.destroy()

    # Create the root window
    root = tk.Tk()
    root.title("Text Input")

    # Create a title label
    title_label = ttk.Label(root, text=prompt, font=("Helvetica", 16), wraplength=800)
    title_label.pack(padx=10,pady=10)

    # Create a frame for the text box and scrollbar with a border
    frame = ttk.Frame(root, padding="10", relief="solid", borderwidth=1)
    frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

    # Create a text box
    text_box = tk.Text(frame, wrap=tk.WORD, width=50, height=10, font=("Helvetica", 12))
    text_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

    # Create a scrollbar
    scrollbar = ttk.Scrollbar(frame, command=text_box.yview)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    # Link the scrollbar to the text box
    text_box.config(yscrollcommand=scrollbar.set)

    # Create a submit button
    submit_button = ttk.Button(root, text="Submit", command=on_submit)
    submit_button.pack(pady=10)

    # Initialize user_input
    user_input = None

    # Run the main loop
    root.mainloop()

    # Return the user input
    return user_input