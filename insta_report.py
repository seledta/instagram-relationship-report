import tkinter as tk
from tkinter import filedialog, messagebox
import csv
import os
import sys
import re


# ---------- HTML PARSERS ----------

def _read_main_html(path):
    """
    Reads the HTML file and returns just the <main>...</main> section
    (where Instagram actually lists followers / following).
    """
    with open(path, encoding="utf-8") as f:
        html = f.read()

    match = re.search(r"<main[^>]*>(.*)</main>", html, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1)
    return html  # fallback: whole file


def parse_followers_file(path):
    """
    Followers export (people who follow YOU).

    In your followers HTML, each entry looks like:
      <a target="_blank" href="https://www.instagram.com/username">username</a>
      <div>Nov 20, 2025 8:36 am</div>

    We grab the inner text of those <a> tags as the username.
    """
    main_html = _read_main_html(path)

    usernames = re.findall(
        r'<a[^>]+href="https://www\.instagram\.com/[^"]+"[^>]*>([^<]+)</a>',
        main_html,
        re.IGNORECASE,
    )

    return {u.strip().lower() for u in usernames if u.strip()}


def parse_following_file(path):
    """
    Following export (people YOU follow).

    In your following HTML, each entry looks like:
      <h2 class="... _a6-h _a6-i">username</h2>
      ...
      <a href="https://www.instagram.com/_u/username">...</a>
      <div>Nov 19, 2025 5:56 pm</div>

    We grab the text inside those <h2 ...>username</h2> tags.
    """
    main_html = _read_main_html(path)

    usernames = re.findall(
        r'<h2[^>]*class="[^"]*_a6-h _a6-i[^"]*"[^>]*>([^<]+)</h2>',
        main_html,
        re.IGNORECASE,
    )

    return {u.strip().lower() for u in usernames if u.strip()}


# ---------- PREVIOUS FOLLOWERS STORAGE ----------

def get_storage_path():
    """
    Returns the path to previous_followers.txt
    (stored in the same folder as this script).
    """
    if getattr(sys, "frozen", False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "previous_followers.txt")


def load_previous_followers(path):
    """
    Loads previous followers from a text file (one username per line).
    Returns (set_of_usernames, has_previous_flag).
    """
    if not os.path.exists(path):
        return set(), False

    with open(path, encoding="utf-8") as f:
        users = {line.strip().lower() for line in f if line.strip()}
    return users, True


def save_previous_followers(path, followers_set):
    """
    Saves the current followers to previous_followers.txt
    so we can detect unfollowers next time.
    """
    with open(path, "w", encoding="utf-8") as f:
        for u in sorted(followers_set):
            f.write(u + "\n")


# ---------- CORE LOGIC ----------

def build_categories(following, current_followers, previous_followers=None):
    """
    Builds the 4 relationship categories:
      - Fan        : follow you, you don't follow back
      - Mutual     : follow each other
      - One-sider  : you follow them, they don't follow you
      - Unfollower : used to follow before, don't now
    """
    previous_followers = previous_followers or set()

    fans = current_followers - following
    mutuals = current_followers & following
    one_siders = following - current_followers
    unfollowers = previous_followers - current_followers

    return {
        "Fan": fans,
        "Mutual": mutuals,
        "One-sider": one_siders,
        "Unfollower": unfollowers,
    }


def export_to_csv(categories_dict, output_path):
    """
    Exports all categories to a CSV with columns:
      username, category
    """
    rows = []
    for category, users in categories_dict.items():
        for u in sorted(users):
            rows.append([u, category])

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["username", "category"])
        writer.writerows(rows)


# ---------- UI HELPERS ----------

def browse_file(var):
    file_path = filedialog.askopenfilename(
        title="Select HTML file",
        filetypes=[
            ("HTML files", "*.html *.htm"),
            ("All files", "*"),
        ],
    )
    if file_path:
        var.set(file_path)


def run_report():
    following_path = following_var.get().strip()
    current_followers_path = followers_var.get().strip()

    if not following_path or not current_followers_path:
        messagebox.showerror(
            "Missing files",
            "Please select BOTH:\n- Following file\n- Current followers file."
        )
        return

    try:
        # Parse files into sets of usernames
        following = parse_following_file(following_path)
        current_followers = parse_followers_file(current_followers_path)

        # DEBUG: print what we actually parsed (everything)
        print("Following count:", len(following))
        print("All following:", sorted(list(following)))
        print("Current followers count:", len(current_followers))
        print("All followers:", sorted(list(current_followers)))

        # Load previous followers (if any)
        storage_path = get_storage_path()
        previous_followers, has_previous = load_previous_followers(storage_path)

        # Build categories
        categories = build_categories(
            following,
            current_followers,
            previous_followers if has_previous else None
        )

        # Ask where to save CSV
        default_name = "insta_report.csv"
        output_path = filedialog.asksaveasfilename(
            title="Save report as",
            defaultextension=".csv",
            initialfile=default_name,
            filetypes=[("CSV files", "*.csv")]
        )

        if not output_path:
            return  # user cancelled

        # Export data
        export_to_csv(categories, output_path)

        # Save current followers as new "previous" for next run
        save_previous_followers(storage_path, current_followers)

        # Build message text with counts
        if has_previous:
            unf_text = f"Unfollowers: {len(categories['Unfollower'])}"
        else:
            unf_text = "Unfollowers: N/A (no previous data; baseline saved for next run)"

        msg = (
            f"Report saved:\n{output_path}\n\n"
            f"Fans: {len(categories['Fan'])}\n"
            f"Mutuals: {len(categories['Mutual'])}\n"
            f"One-siders: {len(categories['One-sider'])}\n"
            f"{unf_text}"
        )
        messagebox.showinfo("Done", msg)

    except Exception as e:
        messagebox.showerror("Error", f"Something broke:\n{e}")
        print("Error while running report:", repr(e))


# ---------- MAIN WINDOW ----------

root = tk.Tk()
root.title("Instagram Relationship Report")

# Make the window bigger and clearer
root.geometry("900x260")
root.resizable(False, False)

following_var = tk.StringVar()
followers_var = tk.StringVar()

# Row 1: Following file (people YOU follow)
frame1 = tk.Frame(root)
frame1.pack(fill="x", padx=10, pady=10)

tk.Label(frame1, text="Following file (people YOU follow):").pack(anchor="w")

following_entry = tk.Entry(frame1, textvariable=following_var, width=70)
following_entry.pack(side="left", padx=(0, 10))

tk.Button(
    frame1,
    text="Browse",
    width=10,
    command=lambda: browse_file(following_var)
).pack(side="left")

# Row 2: Current followers file (people who follow YOU)
frame2 = tk.Frame(root)
frame2.pack(fill="x", padx=10, pady=10)

tk.Label(frame2, text="Current followers file (people who follow YOU):").pack(anchor="w")

followers_entry = tk.Entry(frame2, textvariable=followers_var, width=70)
followers_entry.pack(side="left", padx=(0, 10))

tk.Button(
    frame2,
    text="Browse",
    width=10,
    command=lambda: browse_file(followers_var)
).pack(side="left")

# Run button at the bottom
tk.Button(
    root,
    text="Run report",
    command=run_report,
    height=2,
    width=20
).pack(pady=20)

root.mainloop()