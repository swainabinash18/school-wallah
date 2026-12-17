# School Universe website

A static website for all 29,900 CBSE schools. It needs no server and no database, so it runs free on GitHub Pages.

## What is in this folder

| Path | What it is |
|---|---|
| `index.html` | The whole website: Explore, Near me, Compare, Data check |
| `data/schools.json` | Short record for every school: name, state, district, PIN code, lat/lng, category |
| `data/s/<state>.json` | Full details per state: address, school phone, email, website, trust, affiliation dates |
| `data/meta.json` | Lists of states, districts, categories, levels |
| `data/schools_master.csv` | Clean master file (principal name, phone and email removed) |
| `tools/make_data.py` | Rebuilds the `data/` files from a new CSV |
| `.github/workflows/deploy.yml` | Publishes the site to GitHub Pages automatically |
| `.nojekyll` | Tells GitHub Pages to serve files as they are |

Principal name, phone and email are not in any file. Only the school's official phone, email and website are shown.

> The `.github` folder and `.nojekyll` file start with a dot. On a Mac they are hidden in Finder (press Cmd + Shift + . to show them). On Windows they show normally.

---

## Part 1: Put the site on GitHub

You need a free GitHub account. The examples use the repo name `school-wallah`; use any name you like.

### Step 1: Create the repository (skip if you already have `school-wallah`)

1. Go to github.com and sign in.
2. Click **+** (top right) > **New repository**.
3. Repository name: `school-wallah`.
4. Choose **Public**. (GitHub Pages is free only for public repos on a free account.)
5. Click **Create repository**.

### Step 2, option A: Upload from a computer (recommended)

1. Unzip `school-universe-website.zip` on your computer.
2. Open the repo on github.com. Click **Add file** > **Upload files** (on an empty repo, click the **uploading an existing file** link).
3. Open the unzipped folder. Select everything inside it (`index.html`, `data`, `tools`, `.github`, `.nojekyll`, `README.md`) and drag it into the browser window. Use Chrome or Edge; they keep the folder structure.
4. Wait until every file is listed (about 47 files, ~28 MB in total; the largest file is ~12 MB, under GitHub's 25 MB per-file limit).
5. Click **Commit changes**.
6. Check the repo now shows `index.html` and a `data` folder at the top level, and a `.github/workflows/deploy.yml` file.

If the `.github` folder did not upload, create it by hand: **Add file** > **Create new file**, type the name `.github/workflows/deploy.yml`, paste the content of that file from the zip, click **Commit changes**.

### Step 2, option B: Upload from a phone

Phones cannot upload folders, so you upload the zip file itself and GitHub unzips it for you.

1. Open github.com in your phone browser (Chrome or Safari) and sign in. In the browser menu, turn on **Desktop site**; the upload button is easier to find that way.
2. First add the deploy workflow (one time only). In the repo: **Add file** > **Create new file**. Name: `.github/workflows/deploy.yml`. Paste the full content of `deploy.yml` (open it from the zip with any file viewer, or copy it from Part 4 below). Click **Commit changes**.
3. Now **Add file** > **Upload files** > **choose your files** > pick `school-universe-website.zip` (about 5 MB). Click **Commit changes**.
4. The workflow sees there is no `index.html` in the repo root, unzips the newest `.zip`, and publishes what is inside.

Use one option per repo. If the repo root has `index.html`, the workflow uses those files and ignores any zip.

### Step 3: Turn on GitHub Pages

1. In the repo, click **Settings** > **Pages** (left menu).
2. Under **Build and deployment** > **Source**, choose **GitHub Actions**.
3. Click the **Actions** tab. You will see the run **Deploy website to GitHub Pages**. If it ran before Pages was turned on and shows a red cross, open it and click **Re-run all jobs**.
4. When it shows a green tick (1 to 2 minutes), go back to **Settings** > **Pages**. Your link is shown at the top, for example `https://<your-username>.github.io/school-wallah/`.

### Step 4: Check that all data loaded

1. Open your link. The top should say **29,900 schools loaded**.
2. Click the **Data** tab. It should say **All good: every school loaded, no duplicates.**
3. Open **Near me**, click **Use my location** and allow it in the browser. Nearby schools appear with distance in km.

---

## Part 2: Connect your own domain (for example `schoolwallah.in`)

Buy the domain first from any registrar (GoDaddy, Hostinger, Namecheap, Cloudflare, BigRock, etc.). Then:

### Step 1: Add DNS records at your registrar

Open your domain's **DNS settings** (also called "Manage DNS" or "DNS zone"). Delete any old `A` record for `@` and any old `CNAME` for `www` (often a "parking" page). Then add:

| Type | Name / Host | Value / Points to | TTL |
|---|---|---|---|
| A | `@` | `185.199.108.153` | default |
| A | `@` | `185.199.109.153` | default |
| A | `@` | `185.199.110.153` | default |
| A | `@` | `185.199.111.153` | default |
| AAAA (optional, IPv6) | `@` | `2606:50c0:8000::153` | default |
| AAAA (optional) | `@` | `2606:50c0:8001::153` | default |
| AAAA (optional) | `@` | `2606:50c0:8002::153` | default |
| AAAA (optional) | `@` | `2606:50c0:8003::153` | default |
| CNAME | `www` | `<your-username>.github.io` | default |

Notes:
- The CNAME value is your GitHub username plus `.github.io`. Do not add the repo name.
- If you use Cloudflare, set these records to **DNS only** (grey cloud) until HTTPS works.
- To use only a subdomain (like `schools.yourdomain.com`), skip the A/AAAA records and add one CNAME: name `schools`, value `<your-username>.github.io`.

### Step 2: Tell GitHub your domain

1. Repo > **Settings** > **Pages** > **Custom domain**.
2. Type `www.schoolwallah.in` (or `schoolwallah.in`) and click **Save**. GitHub redirects the other form to this one automatically when both are set up as above.
3. GitHub runs a DNS check. It can take from a few minutes up to 24 hours for new DNS to spread. If it says the check failed, wait and click **Save** again.

With the GitHub Actions method there is no need for a `CNAME` file in the repo; the setting in **Pages** is enough.

### Step 3: Turn on HTTPS

1. After the DNS check passes, the **Enforce HTTPS** box under Custom domain becomes clickable (GitHub issues a free certificate, which can take up to an hour).
2. Tick **Enforce HTTPS**.
3. Open `https://www.schoolwallah.in`. You should see the site with a lock icon.

### Step 4 (recommended): Verify the domain

This stops anyone else from using your domain on GitHub Pages.

1. Click your profile photo > **Settings** > **Pages** (the account settings, not the repo settings).
2. Click **Add a domain**, enter `schoolwallah.in`, and GitHub shows a `TXT` record.
3. Add that `TXT` record at your registrar, wait a few minutes, then click **Verify**.

### If something goes wrong

| Problem | Fix |
|---|---|
| Site shows 404 | Check **Actions** has a green tick and **Pages** source is **GitHub Actions**. Check `index.html` is at the top level of the repo (not inside a folder) or that a zip is in the root. |
| "0 schools" or a data error | The `data` folder is missing or not at the top level. Upload it again next to `index.html`. |
| Domain shows the registrar's parking page | Old A/CNAME records still exist. Delete them; wait for DNS. |
| "Enforce HTTPS" is greyed out | DNS is not ready yet, or Cloudflare proxy is on. Wait, or set Cloudflare to DNS only. |
| "Use my location" does nothing | The site must be opened over `https://`. The browser must allow location. |

---

## Part 3: Update the data later

When you get a new CSV with the same columns (affiliation_no, school_code, name, address, district, state, country, pincode, pincode_source, level, affiliated_from, affiliated_to, school_type, medium, gender, year_founded, managing_trust, website, source_url, captured_on, School Phone, School Email, Status, latitude, longitude):

1. Install Python 3 on your computer.
2. In the unzipped site folder run: `python tools/make_data.py "new_file.csv" .`
3. Upload the changed `data` folder to the repo again (**Add file** > **Upload files**; files with the same name are replaced). The site updates in 1 to 2 minutes.

To test on your computer before uploading, run `python -m http.server 8000` in the site folder and open `http://localhost:8000`. Opening `index.html` by double-click does not load the data.

## About locations and km

- The lat/lng in the file is one center point per PIN code, so all schools in a PIN code share one point. Distances are straight-line and can be off by about 1 to 5 km.
- 106 schools had latitude and longitude swapped; the script fixes them.
- 2,475 schools had a point that was wrong (more than 150 km from their own district) or missing. They get their district's center, are marked "approximate", and are left out of near-me results.

---

## Part 4: Content of `.github/workflows/deploy.yml`

Copy this if you need to create the file by hand (phone method):

```yaml
# Deploys the School Universe website to GitHub Pages.
# Works two ways:
#  1. Site files (index.html, data/ ...) are in the repo root -> deploys them.
#  2. Only a .zip of the site is in the repo (phone upload) -> unzips it, then deploys.
# In repo Settings > Pages, set Source to "GitHub Actions".
name: Deploy website to GitHub Pages

on:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: true

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - uses: actions/checkout@v4

      - name: Prepare site folder
        run: |
          set -e
          mkdir -p _site
          if [ -f index.html ]; then
            echo "Using site files from the repo root"
            tar --exclude='./.git' --exclude='./.github' --exclude='./_site' --exclude='*.zip' -cf - . | tar -xf - -C _site
          else
            ZIP=$(ls -t *.zip 2>/dev/null | head -n 1 || true)
            if [ -z "$ZIP" ]; then echo "No index.html and no .zip found in the repo root"; exit 1; fi
            echo "Unzipping $ZIP"
            unzip -q "$ZIP" -d _unzipped
            INDEX=$(find _unzipped -maxdepth 3 -name index.html | head -n 1)
            if [ -z "$INDEX" ]; then echo "index.html not found inside $ZIP"; exit 1; fi
            (cd "$(dirname "$INDEX")" && tar --exclude='./.github' -cf - .) | tar -xf - -C _site
          fi
          touch _site/.nojekyll
          echo "Files to deploy:"; find _site -type f | wc -l
          test -f _site/data/schools.json

      - uses: actions/configure-pages@v5

      - uses: actions/upload-pages-artifact@v3
        with:
          path: _site

      - id: deployment
        uses: actions/deploy-pages@v5
```
