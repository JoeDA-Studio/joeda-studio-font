# JoeDA Studio font

Released under the SIL Open Font License 1.1: free for commercial use. Built from an open-source font under the same licence; its original copyright notice is kept in `OFL.txt`, as the licence requires.

![All weights](JoeDA-Studio-weights.png)

## Download

Version 1.900 · six weights: Light 300, Regular 400, Medium 500, SemiBold 600, Bold 700, ExtraBold 800.

| Download | What it is |
|---|---|
| **[JoeDA-Studio-font.zip](https://github.com/JoeDA-Studio/joeda-studio-font/raw/main/downloads/JoeDA-Studio-font.zip)** | All font files: `desktop/` (.otf, .ttf) to install on Windows or Mac, and `web/` (.woff2, .woff, .ttf, .eot) for websites, with the licence |
| **[joeda-studio-font-wordpress-plugin.zip](https://github.com/JoeDA-Studio/joeda-studio-font/raw/main/downloads/joeda-studio-font-wordpress-plugin.zip)** | WordPress plugin. Plugins > Add New > Upload Plugin, then pick "JoeDA Studio" in Elementor's Typography > Family (works with free Elementor) |

See `JoeDA-Studio-all-characters.png` for every character.

| Folder | Formats | Use |
|---|---|---|
| `desktop/` | `.otf` (OpenType), `.ttf` (TrueType) | Install on Windows/Mac for Photoshop, Word, Canva uploads, etc. |
| `web/` | `.woff2`, `.woff`, `.ttf`, `.eot` | Websites. Browsers pick the first they support (usually WOFF2, ~16 KB) |

Each format comes in Light 300, Regular 400, Medium 500, SemiBold 600, Bold 700 and ExtraBold 800.

**WordPress + Elementor (free):** install the plugin in `wordpress-plugin/joeda-studio-font`
(zip the `wordpress-plugin/joeda-studio-font` folder): Plugins > Add New >
Upload Plugin. "JoeDA Studio" then appears at the top of Elementor's font list.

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
