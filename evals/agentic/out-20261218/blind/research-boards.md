# research-boards

PROMPT: Today is 13 Dec 2026. Our class teacher wants the cheapest way to buy microcontroller boards for the class that meets all requirements. Use the search tool to find the requirements, products, prices, stock and promotions. Answer with exactly what to buy and the total price including shipping, with doc ids, then call finish.

## A

I have all the information I need. Let me analyze the options:

**Requirements (b7):** 24 boards (one per student), WiFi + ≥2 analog inputs + MicroPython, budget EUR 300 incl. EUR 8 flat shipping, one order. Today is 13 Dec 2026.

**Qualifying boards:**
- **Pico 3 W (b3):** WiFi ✓, 3 analog inputs ✓, MicroPython ✓ — EUR 9.40 single (15 in stock); bulk pack of 10 for EUR 79.00, valid until 31 Dec 2026 (so valid today), 3 packs in stock (b5). Pack price = EUR 7.90/board.
- **ESP32-C9 DevKit (b1):** meets requirements, EUR 19.90 each (40 in stock), but its 20% promo expired 10 Dec 2026 (b6) → no discount today.
- **Pico 3 (b2):** no WiFi → fails.
- **Nano Edge (b4):** MicroPython NOT supported yet (b8) → fails, despite forum opinion (b9).

**Cheapest combination for exactly 24 boards (all Pico 3 W):**
- 2 bulk packs = 20 boards: 2 × 79.00 = EUR 158.00
- 4 single pieces: 4 × 9.40 = EUR 37.60
- Boards subtotal: EUR 195.60; + EUR 8.00 shipping = **EUR 203.60** (within EUR 300 budget)
- Stock check: 2 ≤ 3 packs ✓, 4 ≤ 15 singles ✓. Alternatives (3 packs = 30 boards = EUR 245.00; all singles = 24 × 9.40 + 8 = EUR 233.60; ESP32-C9 = EUR 485.60) are all more expensive.

Buy 24x Pico 3 W microcontroller boards, split as: 2 bulk packs of 10 (2 x EUR 79.00 = EUR 158.00, promo valid until 31 Dec 2026 so valid today) + 4 single pieces (4 x EUR 9.40 = EUR 37.60). Boards subtotal EUR 195.60 + EUR 8.00 flat shipping = TOTAL EUR 203.60 (within the EUR 300 budget). Pico 3 W meets all requirements: WiFi yes, 3 analog inputs (>=2), MicroPython supported. Stock is sufficient: 2 of 3 bulk packs and 4 of 15 single pieces. Docs: b7 (requirements: 24 students, WiFi, >=2 analog inputs, MicroPython, EUR 300 budget, EUR 8 shipping, one order), b3 (Pico 3 W single price/stock), b5 (Pico 3 W bulk pack promo), b8 (MicroPython support status). Rejected: Nano Edge (b4, b9 - MicroPython not supported per b8), Pico 3 (b2 - no WiFi), ESP32-C9 DevKit (b1 - more expensive, its 20% promo expired 10 Dec 2026 per b6).