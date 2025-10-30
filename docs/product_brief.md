# 1) What this app is for

A tiny local web app to turn **text or files** into **ePub** or **PDF** via Pandoc. Single screen, single user, ultra‑simple. Paste, upload, or type → click **Generate ePub** or **Generate PDF** → it downloads and is stored server‑side for later re‑download or deletion.

# 2) Who will use it

* **You** (single user on LAN). No auth.

# 3) Scope — what it will do

## 3.1 Inputs (three ways)

* **Upload**: button + global **drag & drop** (whole window). On drag, fade the UI and show a large **“Drop file”** overlay.
* **Paste (Ctrl+V)**: accept **text**, **HTML**, and **images** from the clipboard.
* **Big text box**: CodeMirror 6 editor; automatic language detection **for syntax highlighting only**; **defaults to Markdown** when in doubt.

## 3.2 Input recognition (server)

* If the upload/paste **has an extension**, we trust it.
* If **no extension**: detect type using **libmagic** (python‑magic). Keep it **simple**, no extra heuristics.
* If image input (file or paste): wrap into a tiny Markdown stub referencing the image so Pandoc can produce **PDF/ePub** with the image as content.

## 3.3 Output

* **Formats & Actions**: Two large buttons — **Generate ePub** and **Generate PDF**.
* **Behavior**: Clicking one disables both buttons and shows a spinner; on success it **downloads immediately** and also **stores** server‑side.
* **No progress UI** beyond spinner.

## 3.4 Generated documents list

* Sourced from a **server‑side folder scan**.
* **Sort** strictly by **modification time descending**.
* Show **icon**, **filename.ext** only (no timestamp in UI).
* On hover: tooltip with generation time.
* On hover, show **delete** icon; always show delete icon on **coarse pointer** devices. Deleting happens **immediately** and shows a **toast with Undo (15s)**. The server moves the file to a **trash** folder and keeps it for **60s**; if Undo is clicked within that window, the file is restored. After 60s, it is permanently deleted.
* On hover show **copy** icon; always show copy icon on **coarse pointer** devices. Clicking the icon copies the URL to the icon.
* Examples of names for text/paste:

  * `Markdown - 30 oct 2025`
  * `Pasted text - 30 oct 2025`

# 4) Out of scope

* No titles/metadata/TOC customization.
* No templates, themes, CSS tuning.
* No auth, quotas, or rate limiting.
* No job queue or concurrency controls (assume light, sporadic use).
* No Docker/K8s work in this repo (handled externally).

# 5) Storage & naming

## 5.1 Where

* **Single output directory** on the server, configurable via env var (e.g., `OUTPUT_DIR`).

## 5.2 Filename scheme (Windows‑style uniqueness)

* Base name chosen from input:

  * Upload uses the **uploaded filename** sans path.
  * Big text box → `Markdown - <DD mon YYYY>`.
  * Paste text/HTML → `Pasted text - <DD mon YYYY>`.
  * Paste image → `Pasted image - <DD mon YYYY>`.
* After conversion, the final **download/stored** name is `<basename>.<ext>`.
* If a name already exists, suffix (1), (2), … before the extension. Example: `file.epub`, `file (1).epub`, `file (2).epub`.

## 5.3 Sorting by modification time

* The UI sorts by **file modification time** descending. The file’s **mtime** at write time represents its creation moment, ensuring stable, intuitive sorting.

# 6) UI — single screen (behaviors)

* A **big Upload button** labeled `Upload file or paste (Ctrl+V)` centered.
* **CodeMirror editor** centered; placeholder: `# Start typing here…`*.”*
* **Two large buttons** below the editor: **Generate ePub** and **Generate PDF**. They disable during conversion and show a spinner. Both buttons are disabled but only the clicked button shows a spinner.
* **Generated documents** section below, centered, listing latest first.

# 7) API (plain language)

* **POST** `/convert` – Convert from any input source to desired output.

  * **Multipart** for file uploads; text fields for pasted/typed content.
  * Fields:

    * `output_ext` (required): `epub` or `pdf` (selected by the button clicked).
    * One of:

      * `file`: uploaded file; optional `original_filename` if needed.
      * `text`: raw text (defaults to Markdown unless `content_type` says otherwise).
      * `html`: full HTML string.
      * `image`: pasted image (PNG/JPEG/WebP) – server wraps into Markdown for Pandoc.
  * Response: **streams the resulting file** (download) and writes it to `OUTPUT_DIR`.

* **GET** `/documents` – List documents in `OUTPUT_DIR` sorted by modification time desc.

  * Returns: `[{ name, size, modified_at, ext, icon }]`.

* **GET** `/documents/{name}` – Download a stored file.

* **DELETE** `/documents/{name}` – Immediately move the file to a server-side **trash** and start a 60s expiry; response returns `{ expires_in: 60 }`.

* **POST** `/documents/undo` – Body `{ name }`; if the file is still in trash, restore it and return 200; if already purged or not found, return 404.

# 8) Conversion logic (server)

1. **Normalize input**

   * If `file` has **no extension** → detect with **libmagic** → synthesize extension for Pandoc.
   * If `text` and an explicit `content_type` is missing → **treat as Markdown**.
   * If `html` → pass through to Pandoc.
   * If `image` → write temp image; create a Markdown doc with a single `![](image)` so Pandoc can render it.

2. **Choose output**

   * `Generate ePub` → `pandoc input -o <tmp>.epub`.
   * `Generate PDF` → `pandoc input -o <tmp>.pdf --pdf-engine=xelatex` (default; see §9).

3. **Finalize**

   * Pick final filename with Windows‑style uniqueness.
   * Move `<tmp>` to `OUTPUT_DIR` and stream to client.

# 9) Dependencies & versions (server)

* **Pandoc ≥ 3.x** (current stable) – core converter.
* **PDF engine**: fixed to **`xelatex`** (via TeX Live minimal) for reliability and Unicode fonts.
* **TeX Live minimal for xelatex**: packages `xelatex`, `fontspec`, `geometry`, `hyperref`, `xcolor`, `microtype`, `ulem`, plus basic fonts (ship `Noto`/`DejaVu`).
* **libmagic + python‑magic** for type detection.
* **No LibreOffice required** (Pandoc reads DOCX natively).
* **No OCR** (out of scope).

# 10) Non‑functional

* **Performance**: acceptable single‑user latency; typical conversions are sub‑seconds to a few seconds.
* **Concurrency**: no queue/limits.
* **Security**: sanitize filenames (strip paths), refuse absolute paths and `..` segments; cap upload size via web server; do not fetch remote URLs.
* **Observability**: simple request logging; expose metrics later if desired.

# 11) Acceptance criteria

* Upload, drag‑drop overlay, and Ctrl+V all work; images and HTML pastes are accepted.
* Editor defaults to Markdown; language highlighting is automatic and cosmetic.
* **Generate ePub** and **Generate PDF** buttons disable + spinner; on success, file downloads and appears in list.
* List shows filenames with icons; hover shows generation time; hover (or always on coarse pointer) shows delete; **delete is immediate** and shows a **15s Undo toast**; server purges after **60s** unless undone; hover shows a copy icon.
* Sorting is newest‑first by modification moment (**mtime** at write time).
* Windows‑style unique naming is applied.

# 12) Implementation notes

* **Frontend**: React + TS, Tailwind, CodeMirror; keep the screen visually centered and minimal. Use your existing app shell patterns. No extra state beyond the single screen.
* **Backend**: Flask service with one conversion endpoint; call Pandoc via subprocess; stream output using `send_file`/`wsgi.file_wrapper` to avoid buffering large files.
* **Testing**: happy‑path conversions from Markdown, DOCX, HTML, and an image; duplicates naming; deletion; list sorting order.
