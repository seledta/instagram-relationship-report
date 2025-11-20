# Instagram Relationship Report

A small Python + Tkinter app that lets you analyze your Instagram connections **locally** using your official Instagram data export.

It classifies your connections into:

- **Fans** – people who follow you, but you don't follow back  
- **Mutuals** – you follow each other  
- **One-siders** – you follow them, but they don't follow you  
- **Unfollowers** – people who used to follow you before, but don't anymore  

All processing happens on your own machine. No login, no API, no scraping so this is within instagrams compliance policies

---

## How it works

1. Go to Instagram and request your data export (HTML format).
    STEPS:
    - Go to profile
    - Click the 3 horizontal bars in the top RIGHT of your screen
    - Click "Accounts Center"
    - Click "Your information & permissions"
    - Click "Export your information"
    - Select "Create Export"
    - Select "Export to Device"
    - Select "customize information"
    - Clear All, (may need to scroll down to ensure all areas are unchecked)
    - Select ONLY  "Followers & Following" which can be found under "Connections'
    - Click "Save"
    - Export
2. Download the **Followers** and **Following** HTML files. (found in the connections folder)
3. Run this app locally.
4. Use the UI to:
   - Select your **Following** file (accounts you follow)
   - Select your **Followers** file (accounts that follow you)
5. Click **Generate CSV report** and choose where to save it.

The app outputs a CSV with two columns:

- `username`
- `category` (Fan, Mutual, One-sider, Unfollower)

On the **first run**, the app saves a baseline list of your followers.  
On **later runs**, it compares the new export to that baseline and identifies **Unfollowers**.

---

## Requirements

- Python 3.10+  
- Tkinter (included with the standard Python installer on macOS/Windows)


## Privacy

This tool never logs into your Instagram account and never sends your data anywhere.

- You provide the HTML exports manually.
- All parsing happens locally on your machine.
- You control the CSV output.
---

## How to run

Clone the repo and run:

```bash
cd instagram-relationship-report
python3 insta_report.py
