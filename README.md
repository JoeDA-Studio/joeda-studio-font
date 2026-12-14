# JoeDA Studio font

Released under the SIL Open Font License 1.1: free for commercial use. Built from an open-source font under the same licence; its original copyright notice is kept in `OFL.txt`, as the licence requires.

![All weights](JoeDA-Studio-weights.png)

## Download

Version 1.900 · six weights: Light 300, Regular 400, Medium 500, SemiBold 600, Bold 700, ExtraBold 800.

| Download | Location in this repo | What it is |
|---|---|---|
| **[joeda-studio-font-complete.zip](https://github.com/JoeDA-Studio/joeda-studio-font/raw/main/downloads/joeda-studio-font-complete.zip)** | `downloads/joeda-studio-font-complete.zip` | **The complete package, ready to upload to WordPress.** A WordPress plugin that also carries every font file (.woff2, .woff, .ttf, .otf, .eot in all six weights), the licence, this README and the previews |
| **[JoeDA-Studio-font.zip](https://github.com/JoeDA-Studio/joeda-studio-font/raw/main/downloads/JoeDA-Studio-font.zip)** | `downloads/JoeDA-Studio-font.zip` | Font files only, for your computer or other apps: `desktop/` (.otf, .ttf) and `web/` (.woff2, .woff, .ttf, .eot) |

### Install in WordPress and Elementor

1. Download **joeda-studio-font-complete.zip**. Don't unzip it.
2. In WordPress: **Plugins > Add New > Upload Plugin**, choose the zip, then **Install Now** and **Activate**.
3. In Elementor (free or Pro): open any widget's **Typography > Family** and pick **JoeDA Studio**. It's at the top of the list, in its own group. Weights 300 to 800 all work.
4. In your own CSS: `font-family: 'JoeDA Studio', sans-serif;` or add the class `joeda-font`.

**Elementor Pro's Custom Fonts screen** isn't needed once the plugin is active. If you'd rather use it, unzip the complete package and upload the files from its `fonts/` folder (one WOFF2, WOFF and TTF per weight) under **Elementor > Custom Fonts > Add New**.

See `JoeDA-Studio-all-characters.png` for every character.

| Folder | Formats | Use |
|---|---|---|
| `desktop/` | `.otf` (OpenType), `.ttf` (TrueType) | Install on Windows/Mac for Photoshop, Word, Canva uploads, etc. |
| `web/` | `.woff2`, `.woff`, `.ttf`, `.eot` | Websites. Browsers pick the first they support (usually WOFF2, ~16 KB) |

Each format comes in Light 300, Regular 400, Medium 500, SemiBold 600, Bold 700 and ExtraBold 800.

Characters: A–Z, a–z, 0–9, all keyboard symbols, accented Latin letters
(À–ÿ), curly quotes, dashes, bullet, ellipsis, € £ ¥ © ® ™, arrows.

## Use on the website (without the plugin)

Load only the weights a page uses (the header logo needs Bold only).
If the file fails to load, the browser falls back to the next font in the list
from Google Fonts, then to the system sans-serif.

```css
@font-face {
  font-family: 'JoeDA Studio';
  src: url('JoeDAStudio-Bold.eot');
  src: url('JoeDAStudio-Bold.eot?#iefix') format('embedded-opentype'),
       url('JoeDAStudio-Bold.woff2') format('woff2'),
       url('JoeDAStudio-Bold.woff') format('woff'),
       url('JoeDAStudio-Bold.ttf') format('truetype');
  font-weight: 700;
  font-style: normal;
  font-display: swap;
}
.logo-word {
  font-family: 'JoeDA Studio', sans-serif;
  font-weight: 700;
}
```

Repeat the `@font-face` block for each other weight you use, changing
the file name and `font-weight`.

## Licence

`OFL.txt` must stay with the font files. You can use, embed and share the
font, including in commercial work; you can't sell the font files on their own.
