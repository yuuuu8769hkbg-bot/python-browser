# Teacher Requirements — PyBrowser

This document preserves the teacher's supplied requirements and maps them to the project.

## Teacher's original wording

> Hello. Here’s what can be improved.
> 1. All browser UI elements should be labeled in English (English/Chinese is acceptable).
> 2. Security indicator (HTTPS padlock)
> Currently there is no indication in the address bar of whether the connection is secure. This is a basic element of any browser.
> 3. Private mode (Incognito)
> Opening a tab that does not save history and does not share cookies with regular tabs.
> 4. Find in page (Ctrl+F)
> A standard feature of any browser, but it is missing.
> 5. Context menu (right-click)
> Right-clicking a link/image works:
> • “Copy link address”
> • “Copy image address”
> The rest does not work.
> 6. Reader Mode — bring it back from Tiny Browser!
> 7. Packaging as .exe so the user can launch the browser without Python.
> The most important items are 1, 5, and 7. The rest are desirable.

## Priority order

**Highest priority:** (1) English / bilingual browser UI, (5) working right-click context menu, and (7) standalone Windows EXE packaging.

**Also required for the requested complete version:** (2) HTTPS security indicator, (3) private/incognito mode, (4) Ctrl+F, and (6) Reader Mode.

## Implementation mapping

| No. | Teacher requirement | Project implementation |
|---|---|---|
| 1 | All browser UI elements in English (English/Chinese acceptable) | English is the first-launch default. English, Chinese, and Russian can be selected. Browser menus, toolbar labels, tooltips, dialogs, and context-menu labels use the selected UI language. |
| 2 | HTTPS padlock / connection security indication | Address-bar toolbar displays a green lock for HTTPS and a warning for HTTP, with an explanatory tooltip. |
| 3 | Incognito: no history and no shared cookies with regular tabs | Private tabs use a separate temporary WebEngine profile, do not add history entries, and do not share cookies with regular tabs. |
| 4 | Find in page (Ctrl+F) | Floating find bar with match count, previous/next, close, and Escape support. |
| 5 | Working right-click context menu | Custom context menu supports navigation, save page, open link in tab/window, save link, copy link address, save image, open image, copy image address, and page translation. Link/image actions are enabled only when the clicked target exists. Save link and save image use QWebEnginePage.download(url), and the download handler opens a Save File dialog. |
| 6 | Restore Reader Mode from Tiny Browser | Reader Mode extracts the main article text into a clean reading layout; toggle again to return to the original page URL. |
| 7 | Package as EXE without requiring Python | GitHub Actions builds a standalone PyInstaller Windows onedir application and uploads the complete folder as a ZIP artifact. The target PC does not need Python; keep the entire output folder together. |

## Context-menu acceptance test

On a normal web page, right-click a blank area and verify that Back, Forward, Reload, Save page, and Translate Page appear.

On a link, verify that these actions work: Open link in new tab, Open link in new window, Save link, and Copy link address.

On an image, verify that these actions work: Save image, Open image, and Copy image address. Save image and Save link should open a file-save dialog and create the downloaded file after confirmation.

## Windows acceptance checklist

- [ ] First launch shows English browser UI.
- [ ] Language selector switches to Chinese and back to English.
- [ ] HTTPS page shows a lock; HTTP page shows a not-secure warning.
- [ ] A private tab does not see regular-tab cookies and does not appear in browsing history.
- [ ] Ctrl+F finds text and shows the match count.
- [ ] Reader Mode opens and can return to the original page.
- [ ] Right-click menu appears on blank page, link, and image.
- [ ] Save page, Save link, and Save image each complete a real save operation.
- [ ] Open link in new tab/window and Open image work.
- [ ] Copy link address and Copy image address put the correct URL on the clipboard.
- [ ] Translation can switch repeatedly between English, Chinese, and Russian.
- [ ] GitHub Actions produces the Windows EXE artifact; the EXE runs on a computer without Python.

## Verification note

Source-level syntax and archive checks do not replace the Windows acceptance tests above. In particular, download dialogs, browser profile behavior, Reader Mode, and EXE startup must be tested on Windows with Qt WebEngine installed / packaged.
