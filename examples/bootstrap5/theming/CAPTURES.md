# Acme Roasters theme captures

Captured on **2026-12-07 UTC** from the actual public CoreUI and Tabler demos. These are seeded fictional
business records, not customer endorsements. The Bootstrap example runs from this repository and requires
`docs/assets/theming/` to be present. That directory contains only the four canonical PNGs; Django's
`theming` static prefix and the documentation build consume the same files. Keep this receipt here, outside
the exported image directory.

## Pages and selected record

| Theme | Orders overview | Order detail, followed from the actual list |
|---|---|---|
| CoreUI | https://django-crud-views-coreui-demo.onrender.com/orders/ | https://django-crud-views-coreui-demo.onrender.com/customer/11/order/67/detail/ |
| Tabler | https://django-crud-views-tabler-demo.onrender.com/orders/ | https://django-crud-views-tabler-demo.onrender.com/customer/11/order/67/detail/ |

Both logins used the published **alex / demo** account. Each login page describes Alex as **Owner: sees
everything, including the manage pages**. The authenticated shell displays **Alex Acme / Member**; that
display was left unchanged. These are the downstream demo credentials, separate from the Bootstrap
example's accounts.

Match by the displayed business identity and contents, not by an assumed shared database primary key:

- **Order #1067**, **Bücherstube & Kaffee**, **Confirmed**, created **04 Dec 2026**.
- Cajamarca Dark, Whole bean, 1 kg: quantity 8 × €12.50 = €100.00.
- V60 02 dripper: quantity 1 × €28.00 = €28.00.
- Distribution tool: quantity 1 × €24.00 = €24.00.
- Subtotal **€152.00**, Tier C discount **€7.60**, total **€144.40**.
- Delivery: Shop, Rösterei-Allee 52, 57447 Leipzig; requested roast date **10 Dec 2026**; notes empty.
- Available actions include **Cancel order**, **Mark roasted**, update, packing slip and more actions.

Both detail images show Alex Acme confirming Draft → Confirmed on 04 Dec 2026. Their seeded history times
differ: **05:58 CoreUI**, **06:06 Tabler**. The demos reset while waking again for the overview captures.
Following #1067 from both fresh lists reconfirmed all the business values above, with history times now
**06:32 CoreUI** and **06:33 Tabler**. The approved detail images were retained. No business record, state,
timestamp, downstream source or deployment was edited to manufacture parity.

Both actual Orders **Show code** panels were inspected during the initial capture session and showed
the sales view source. They are closed in every published image. Both deployed application revisions are
**unknown**. Visible footer versions are CoreUI **5.9.1** and Tabler **1.6.1**; these are UI framework labels,
not evidence of an application commit.

## Capture conditions

All four images use **1440 × 1100 CSS pixels**, **device scale 1**, normal browser zoom, **light mode**,
**English** (`lang="en"`) and scroll position **(0, 0)**. Each is a full viewport PNG from Chromium CDP
`Page.captureScreenshot`, with `captureBeyondViewport=False`. Browser chrome is not included. No image
editing, rescaling, annotation, compositing or post-capture optimization was performed. The lossless PNG
output totals **590,872 bytes**; no duplicate thumbnails or image-processing dependency is needed.

For both overviews:

- URL has no query string; no filter or custom sort is applied. The status field is **Any status**.
- **Filter Orders** is expanded so its status selector and Apply Filter / Reset Filter controls are visible.
- Default newest-first ordering is retained; #1072 leads and the matching #1067 is the sixth row.
- Page **1**, **20 rows** of **72** records; pagination remains below the viewport.
- No selected rows, open source panels, dialogs or tooltips. The selected order is visibly Confirmed.
- CoreUI shows the unselected bulk **Mark roasted** / **Cancel orders** controls. The deployed Tabler list
  does not expose those bulk controls. Its create/filter/row links remain visible. Captures preserve that
  real interface difference.

Both detail images show the complete three-line order, customer, delivery, status, workflow actions and
history. Filter/source panels are closed and no dialog is open.

## Canonical files

All paths below are relative to `docs/assets/theming/`. Preview and full-size links use the same file.

| Filename | Agreed English caption | Dimensions | Bytes |
|---|---|---|---:|
| `coreui-order-detail.png` | CoreUI — Order detail | 1440 × 1100 | 149479 |
| `coreui-orders-overview.png` | CoreUI — Orders overview | 1440 × 1100 | 168369 |
| `tabler-order-detail.png` | Tabler — Order detail | 1440 × 1100 | 127172 |
| `tabler-orders-overview.png` | Tabler — Orders overview | 1440 × 1100 | 145852 |

SHA-256 receipts:

```text
9545eb408c79b23701bb90d01bba4b08dfdfe932c05aaa34a6843b05f6ffdb8d  coreui-order-detail.png
76ff8abce9d1bb1da53b7b709d27e01972ae7ccfbbc25359fa8999ebb6eeed6f  coreui-orders-overview.png
fa0a1ef946b63596b06d4222a76d07911cb8813cc51e26736ae4ddeb66b83551  tabler-order-detail.png
4ccbe9ebbb293c3a4dfc7861a10739180b648bf07f6428fefc79fa93f7a0952d  tabler-orders-overview.png
```

## Manual refresh

1. Open both Orders URLs and sign in with the published owner account. Allow a bounded Render warm-up
   with at most two retries and waits no longer than 60 seconds. If either application, login, required
   screen or matching record is unavailable, retain the existing images and record the missing evidence.
2. Select corresponding populated orders by displayed number, customer, workflow state, line items and
   total. Follow each actual list link. Do not edit records to make them match. Recheck Show code and
   available actions; account for reseeding and disclose history-time differences.
3. Use the same viewport, device scale, language, light mode and normal zoom in both themes. Capture
   detail first and overview second, keeping the recorded filter, sorting, page and scroll conditions.
   Close source panels and dialogs and remove hover/focus tooltips before taking actual browser captures.
4. Compare all four images at full size for readable required information and matching order/state. Save
   exactly these four filenames and update this note with actual URLs, dates, settings, dimensions, sizes,
   hashes and known revision (or explicitly unknown). Keep any interim captures outside the asset directory.
5. From `examples/bootstrap5`, run
   `PYTHONPATH=../../src ../../.venv/bin/python -m pytest theming/tests.py -q`.
   Check both the example and built documentation at desktop/mobile sizes, and open every full-size link.
   Final publication checks also exercise isolated manifest static collection and the strict docs build.

Refresh is a manual maintenance operation; no capture service, scheduler or downstream application change
is part of this showcase.
