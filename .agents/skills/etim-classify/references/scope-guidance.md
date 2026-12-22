# ETIM Classification Scope Guidance

Read this reference before deciding ambiguous electrical, lighting, HVAC,
datacom, or industrial ETIM clusters.

## Core ETIM Rules

An ETIM class answers **"what IS this product"**, not what it is made of, who
sells it, or what it is used with.

- **Choose only from served `candidates`, or `null`.** Never invent a code.
- **Samples beat vendor category names.** Vendor headings ("System Components",
  "Solutions", "Accessories") are hints; sample titles, specs, and datasheet
  page-1 excerpts (`pdf_excerpt`) win whenever they disagree.
- **Prefer the most specific class covering ALL samples.** If samples belong to
  different product types, return `null` and explain the split in `rationale`.
- **Accessories vs main devices.** A mounting bracket, cover, lens, or guard
  sold on its own is an accessory/cover class, never the energized luminaire or
  device it fits.
- **OEM miniature switch vs control switch.** Use published construction and
  application to distinguish a miniature switch built into OEM equipment from a
  complete control switch. Look at published equipment role, not panel mount
  alone.
- **Inline vs branch splices.** An inline butt splice joins two ends; a branch
  splice makes a tap. Never infer conductor material from barrel material alone;
  use published conductor ratings.
- **Hazardous-area fixtures.** Compare listed hazardous-area class and mounting;
  never infer an unlisted protection technique.
- **Acronyms are not evidence.** Identical short codes mean different things
  across brands (e.g. Channell "HRV" = underground vault, not heat recovery).

## High-Value Electrical Disambiguation Checks

1. **Weatherproof enclosure/box cover vs indoor wallplate:**
   - Weatherproof / wet-location / outdoor box covers (gasketed, flip-lid,
     while-in-use, FS/FD box mounting) belong under **surface-mount box/housing
     covers** (`EC002655` or weatherproof cover classes), NOT indoor domestic
     switch cover plates (`EC000011` / `EC000007`).
2. **Companion / coordinating remote vs master dimmer/timer/switch:**
   - Check whether the device directly switches/dims load or only signals a
     primary timer/dimmer/switch. Use datasheet page-1 (`pdf_excerpt`) to verify
     whether Catalog files coordinating units with the primary device family
     or as remote transmitters, and calibrate confidence honestly (`<= 0.75`)
     when ambiguous.
3. **RF / bus wireless receiver vs mechanical installation switch:**
   - A wireless wall switch **receiver** / EnOcean / bus actuator switches load
     via radio/bus telegrams (`EC001097` switch actuator / RF receiver) unless
     the manufacturer's primary class in the shortlist is a standard wall switch
     (`EC001590`) and no bus-actuator class fits the published system.
4. **Dimmer vs lighting control system controller:**
   - A standalone wall-box dimmer controlling a local load directly is a
     **Dimmer** (`EC000025`). Use **Controller for light controlling system**
     (`EC000534`) when the product is explicitly part of a networked / room
     lighting control system (e.g. Lumina RF, DALI/0-10V room controller).

## Confidence Calibration

- `0.90–1.00`: samples and `pdf_excerpt` plainly prove this class.
- `0.70–0.89`: confident, though evidence is thin or slightly narrower/broader.
- `0.40–0.69`: genuinely uncertain, borderline between 2 served classes, or mixed.
- `<= 0.60`: **hard cap** whenever samples are bare part numbers without text.
- Escalation rule: clusters with confidence `< 0.85` and `product_count >= 2`
  should be flagged for stronger-model review or 3-voter consensus.
