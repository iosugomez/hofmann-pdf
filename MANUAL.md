# hofmann-pdf — User Manual

This guide explains how to install and use **hofmann-pdf** step by step, even if you have never used a command-line tool before.

hofmann-pdf downloads a **publicly shared** Hofmann online photo book and turns it into a PDF file.

---

## 1. Before you start

You need:

1. A computer running Windows, Linux or macOS.
2. Python 3.10 or newer.
3. A **public share link** of the Hofmann photo book you want to download.

> **Important:** The link from your private account (for example, a link that starts with `myaccount.hofmann.es/online-products/...`) will **not** work. You must use the **share link**, which contains `widgetId` and `securityId` in the address.

---

## 2. Get the correct share link

1. Sign in to Hofmann and open the photo book from **My Account → Online products**.
2. Look for the option to **share** the online photo book and create/copy the public link.
3. Paste the link somewhere to inspect it. It should look like this:

   ```
   https://www.hofmann.es/view-online-photo-book?widgetId=00000000-0000-0000-0000-000000000000&securityId=11111111-1111-1111-1111-111111111111
   ```

   The values shown above are fictitious examples. Your link will have different values.

Keep that link handy for the next steps.

---

## 3. Install Python

If you already have Python 3.10 or newer, skip to step 4.

### Windows

1. Go to <https://www.python.org/downloads/> and download the latest Python 3 installer.
2. Run the installer.
3. On the first screen, tick **“Add python.exe to PATH”**.
4. Click **Install Now** and wait for it to finish.

To check the installation, open **PowerShell** or **Command Prompt** and run:

```powershell
python --version
```

You should see a version number such as `Python 3.12.4`.

### Linux

Most Linux distributions include Python 3. Check it by opening a terminal and running:

```bash
python3 --version
```

If it is missing or older than 3.10, install it with your distribution's package manager. For example:

- **Ubuntu / Debian:** `sudo apt update && sudo apt install python3 python3-pip`
- **Fedora:** `sudo dnf install python3 python3-pip`
- **Arch Linux:** `sudo pacman -S python python-pip`

---

## 4. Install hofmann-pdf

Download or clone this repository to a folder on your computer, then open a terminal **inside that folder**.

### Option A — pipx (recommended)

pipx installs command-line tools in their own isolated environment.

1. Install pipx:

   - **Windows:**
     ```powershell
     python -m pip install --user pipx
     python -m pipx ensurepath
     ```
     Close and reopen the terminal after running the second command.

   - **Linux:**
     ```bash
     python3 -m pip install --user pipx
     python3 -m pipx ensurepath
     ```
     Close and reopen the terminal after running the second command.

2. Install the tool from the repository folder:

   ```bash
   pipx install .
   ```

### Option B — pip

```bash
python -m pip install .
```

On Linux you may need `python3 -m pip install .`.

### Option C — run without installing

From the repository folder:

```bash
python -m hofmann_pdf --help
```

On Linux use `python3 -m hofmann_pdf --help`.

### Check the installation

The most reliable way to run the tool on every system is:

```bash
python -m hofmann_pdf --version
```

On Linux you may need `python3 -m hofmann_pdf --version`.

If `hofmann-pdf --version` works in your terminal, you can also use the shorter command. If it says “not recognized” or “command not found”, just keep using `python -m hofmann_pdf`.

---

## 5. Create the PDF

In the terminal, run the command with your share link inside quotes:

```bash
python -m hofmann_pdf "PASTE_YOUR_SHARE_LINK_HERE"
```

Example with a fictitious link:

```bash
python -m hofmann_pdf "https://www.hofmann.es/view-online-photo-book?widgetId=00000000-0000-0000-0000-000000000000&securityId=11111111-1111-1111-1111-111111111111"
```

You will see a progress bar while the pages are downloaded and the PDF is built. When it finishes, a green summary shows the number of pages, the size and where the file was saved.

By default the file is created in the folder where you ran the command, with a name like:

```
hofmann-00000000-0000-0000-0000-000000000000.pdf
```

### Choose a different output path

```bash
python -m hofmann_pdf "PASTE_YOUR_SHARE_LINK_HERE" -o my-photobook.pdf
```

Save it in a specific folder:

```bash
python -m hofmann_pdf "PASTE_YOUR_SHARE_LINK_HERE" -o C:\Users\Me\Documents\
```

On Linux:

```bash
python3 -m hofmann_pdf "PASTE_YOUR_SHARE_LINK_HERE" -o ~/Documents/
```

### Keep the downloaded images

```bash
python -m hofmann_pdf "PASTE_YOUR_SHARE_LINK_HERE" --keep-images
```

The original page images will be saved in a folder named after the PDF, ending in `_pages`.

---

## 6. Troubleshooting

### “Invalid link”

- Make sure the link is inside double quotes.
- Make sure it starts with `https://`.
- Make sure it is a link from `hofmann.es` or `hofmann.pt`.

### “The link does not contain a widgetId and a securityId”

You probably copied the private link from your account. Go back to section 2 and copy the **public share link**.

### “The share link is private, expired or invalid”

The link may have expired or been revoked. Open the photo book in Hofmann and create a new share link, then try again.

### “Could not reach the server”

Check your internet connection, then run the command again. The tool automatically retries a few times.

### “hofmann-pdf is not recognized” or “command not found”

- Close and reopen the terminal.
- On Windows, ensure Python was added to PATH.
- Alternatively, run the tool with:

  ```bash
  python -m hofmann_pdf "PASTE_YOUR_SHARE_LINK_HERE"
  ```

### The progress bar looks strange

That usually happens in terminals that do not support colours. The PDF is still created normally.

---

## 7. Uninstall

If you installed with pipx:

```bash
pipx uninstall hofmann-pdf
```

If you installed with pip:

```bash
python -m pip uninstall hofmann-pdf
```

---

## 8. Privacy and responsible use

- The tool does not ask for your Hofmann password and does not access your private account.
- It only downloads content that is available through a public share link.
- Do not share links to photo books that contain personal images without permission.
- Respect copyright and the terms of service of the platforms you use.
