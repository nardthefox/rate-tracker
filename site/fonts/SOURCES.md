# Self-hosted fonts (SIL Open Font License 1.1)

These files are for the GitHub Pages tools only (Rental Calculator and Rates at a glance). They are not used in the Wix-hosted Seller Net Estimator, which keeps Kibitz Pro and Neue Haas Unica Pro from Wix's font service.

No request is made to Google Fonts or to fonts.gstatic.com. Font files are served from this folder, next to the tool.

## Gelasio
- Foundry / authors: The Gelasio Project Authors (Sorkin Type), https://github.com/SorkinType/Gelasio
- License: SIL Open Font License 1.1 (OFL-Gelasio.txt)
- Upstream commit: 7ab20e7e5c42791e603b9ee3201a0b49849cfdb2 (2026-06-06)
- Upstream files (sha256):
  - fonts/ttf/Gelasio-Regular.ttf  48c797fbe0e07c48a18cb962e7bdfa23f19618327dddf54093265328dc9eb39d
  - fonts/ttf/Gelasio-Bold.ttf     e0ef3addf1acf35f5c6aef2be00d0a2c01363bf70a5950e16650976051a0c462
  - OFL.txt                        b393cb01867c919b44381512120dc3e4c954c7b47e2035c405f3a324799a4d29
- Subset (latin + the typographic characters used in these tools; weights 400 and 700; woff2):
  - gelasio-400.woff2  b62188eab20abf724503fc8f240e4065137bf658c471fc8e18375dc647f0ee2d
  - gelasio-700.woff2  ba217180c007d1438754a35a9387a17eb8a122b64f684e5ebdad98193ed55e0f

## Roboto
- Foundry / authors: The Roboto Project Authors, https://github.com/googlefonts/roboto-classic
- License: SIL Open Font License 1.1 (OFL-Roboto.txt)
- Official release: v3.016 (2026-06-17) from https://github.com/googlefonts/roboto-3-classic/releases/tag/v3.016
  - Roboto_v3.016.zip sha256 1653dbe12f248da8fb0b9920db7b9496cd677ed3981154f6f15285c8bd4e334f (matches the release digest)
  - Tag commit 5166f3d07889bf7d3732fb72e09623d7e52f862b
- Upstream files used (hinted static TTFs from that zip):
  - hinted/static/Roboto-Regular.ttf  9f300202f482ad59f8b13bc3131a295744d14fd530fa3765a0a11ec87264d203
  - hinted/static/Roboto-Italic.ttf   65e58214106ef45173620f4488006d80de2d666c773c4734148e1d41942cc72b
  - hinted/static/Roboto-Medium.ttf   80ce163ec5ecd91a883aa20e80d31dc74971b55cf658dd7c5e8d21f4e9fcb417
  - hinted/static/Roboto-Bold.ttf     44f13e570a8b3fc42240abfcb3d72fe298f3dd6a25db0c78d0c2495dbd0e9121
  - OFL.txt (from the v3.016 tag)     061402327a96aadb0bfb694a960ed289ecd38d383e396243831ab81feb109c41
- Subset (same character set; weights 400, 400 italic, 500, 700; woff2):
  - roboto-400.woff2   b9910e6016a1905aff256e4d4f988d1aebb8879ccf8de10fc4aff38fdb356293
  - roboto-400i.woff2  ceb6e14b2cc5d56c34ef2990b26b251a813134d7b39ba48279c484620563373b
  - roboto-500.woff2   6b2082caaa40538d31ff2a9fe5f8600e8b7de9f5a18414adb9d4d5f41938d84f
  - roboto-700.woff2   3b25d038ef9b701ec619061c1439737571b6c50e0f92b79a6b88b7ce495655be

CSS uses font-display: swap. Weight 650 in the tools maps to the 700 face (the 700 face is declared as 600–700).
