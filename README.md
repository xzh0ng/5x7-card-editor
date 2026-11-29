# Card Studio — browser edition

Private image editing for 10x7-inch open greeting cards (5x7 folded), including 7x10 portrait/top-fold spreads. Static HTML, CSS, JavaScript, and a bundled PSD decoder. No Python service, Node build, API key, database, or file upload is required.

## Deploy on GitHub Pages

1. Open this repository's **Settings → Pages**.
2. Under **Build and deployment**, select **Deploy from a branch**.
3. Select **main** and **/ (root)**, then **Save**.
4. Wait for GitHub's Pages deployment to finish. The expected project address is `https://xzh0ng.github.io/5x7-card-editor/`; use the actual address shown in Settings → Pages.
5. Share that address with friends. No login is needed to edit images in the published app.

**Private-repository limitation:** GitHub Pages from a private repository requires GitHub Pro, Team, or Enterprise. GitHub Free supports Pages from public repositories only. This repository stays private unless its owner explicitly changes it. A private source repository does not make its published Pages website private; ordinary Pages sites are public.

Official documentation: https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site

If your account is GitHub Free and you want to keep the source private, download this folder and deploy it to a static host that accepts private sources or direct file uploads, rather than purchasing a backend server. Do not put personal card images or credentials in the repository. Imported images are never uploaded by this app.

## Use

- Drop reference JPEG/PSD files and select a reference. Draw a rectangle around its branding; move it or resize with the bottom-right handle.
- Drop task cards. Only 10:7 or 7:10 proportions are supported, with 0.5% tolerance for pixel rounding.
- Rotate reference and task cards independently. Portrait cards retain their top-fold orientation.
- **Move logo** moves the selected new logo. **Draw replacement** selects a rectangle to clear to white. **Clear back panel** clears an entire chosen half. Hover over the buttons for descriptions.
- **Sync location from reference** copies the reference selection's normalized position and size. Orient both cards the same way first. Sync resets separate logo rotation, shows the edited preview, and fits both canvases.
- Resize/rotate the patch, use shared zoom, inspect before/after, or apply settings to other cards of the same orientation. Each task retains its own placement and print settings; the current reference selection applies to the batch.
- Optionally center the card on letter paper, adjust fold-mark length, line thickness, and paper-edge clearance. Marks shorten to respect clearance. Safe-area dashes are preview-only. Scale to Fit is explicit and changes the displayed physical card dimensions.
- Choose a destination folder in a supporting browser (desktop Chrome/Edge and compatible Chromium browsers over HTTPS). Otherwise export downloads one JPEG or one ZIP for multiple cards. A download link remains available if automatic downloading is blocked. Folder outputs use numeric suffixes to preserve existing files.

## DPI and color

A 4000x2800 image represents 10x7 inches at 400 DPI. Letter output is 4400x3400 at that same 400 DPI, or 3400x4400 for portrait. JPEG exports include JFIF density metadata and a bundled sRGB ICC profile; no-guideline exports retain the card's original pixel dimensions. Print at **100% / Actual Size**.

Effective DPI is calculated from pixels and the intended 10x7 physical size, as in the local editor. Conflicting JFIF input DPI generates a warning. JPEG integer density fields round fractional DPI to the nearest integer.

JPEG decoding uses browser color management. PSD import uses the document's saved flattened composite and exports JPEG, not layered PSD. Re-save PSDs with Photoshop's **Maximize Compatibility** enabled. The bundled decoder does not reproduce every Photoshop color mode/feature; CMYK is approximate, and unsupported modes produce errors. For color-critical PSD artwork, import an sRGB JPEG exported from Photoshop. This caveat also means browser PSD output should be visually checked rather than assumed identical to Python/Photoshop.

## Privacy, compatibility, and limits

All decoding, rendering, previewing, and exporting runs in a Web Worker on the user's device. Assets and the decoder are bundled locally; no CDN, remote font, analytics, or backend calls occur. Files stay in the browser session. Reloading clears the workspace. GitHub still serves the website's code and receives ordinary website requests.

Use a current desktop Chrome, Edge, Brave, Firefox, or Safari with Web Worker and OffscreenCanvas support. Available memory varies by device; a 512 MB file-size ceiling and 150-megapixel canvas ceiling are upper limits, not a promise that every file fits. Import large batches in smaller groups on low-memory devices. PSD parsing is sequential to bound memory use.

## Local preview and checks

Run any static server from the parent directory, e.g. `python3 -m http.server 8877`, and open the folder URL. Do not open `index.html` directly as `file://`; module scripts and workers need HTTP/HTTPS.

The optional `browser_test.py` uses Playwright, Pillow, and psd-tools to verify real JPEG/PSD imports, JPEG/ZIP outputs, metadata, portrait/landscape, rotations, custom replacement, sync, zoom, safe margins, scaling, mobile layout, and the absence of backend/external requests. It uses temporary generated artwork only. Adjust its URL and browser executable for your environment.

## Bundled dependency

`vendor/dist/bundle.js`: ag-psd 34.2.3 (MIT), https://github.com/Agamnentzar/ag-psd. Its license is in `vendor/LICENSE`; transitive bundled dependencies are listed in `THIRD_PARTY.md`.
