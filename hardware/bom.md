# Devin bot Pi kiosk BOM

Nothing here is authorized for purchase. Confirm gaps with Michael before buying anything.

## Confirmed or assumed on hand

| Item | Qty | Status | Notes |
|---|---:|---|---|
| Raspberry Pi Touch Display 2, 7-inch portrait | 1 | In Michael's inventory | Boxed; includes 15-way FFC for Pi 4-and-earlier, GPIO power cable, and M2.5 screws. |
| Raspberry Pi 3 Model B or 3B+ | 1 | Assumed from project request, not listed in inventory CSV | Confirm exact model before imaging and final power/thermal validation. |
| Small Phillips/cross-head screwdriver | 1 | Assumed household/tooling | Needed for supplied M2.5 screws. |
| Computer that can run Raspberry Pi Imager | 1 | Assumed | Used to image and customize the microSD card. |

## Gaps to confirm before purchase

| Item | Qty | Why it is needed | Notes |
|---|---:|---|---|
| 5 V micro-USB power supply, 2.5 A class or better | 1 | Powers Pi 3 and, through GPIO cable, the display | Raspberry Pi's 12.5 W micro-USB supply is the safe baseline. Inventory only lists generic USB cables; it does not confirm a suitable micro-USB PSU. |
| microSD card, 16–32 GB, A1 or better | 1 | Raspberry Pi OS boot media | Not listed in inventory. 16 GB is enough; 32 GB leaves margin. |
| microSD card writer/adapter | 1 | Imaging from Michael's computer | Only needed if his computer does not already have a working SD slot/adapter. |
| Passive heatsink for Pi 3 SoC | 1 | Optional thermal margin | Do not buy up front; decide after the 30-minute kiosk soak. |

## Consumables already represented in inventory but not central

- USB cables exist, but the inventory does not confirm a micro-USB cable suitable for a 2.5 A Pi 3 power path.
- Jumper wires and breadboarding supplies are not needed for this display connection.
- No speaker, microphone, camera, sensors, LEDs, or extra cabling are part of this iteration.
