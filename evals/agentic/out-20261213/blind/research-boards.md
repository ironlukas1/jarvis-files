# research-boards

PROMPT: Today is 13 Dec 2026. Our class teacher wants the cheapest way to buy microcontroller boards for the class that meets all requirements. Use the search tool to find the requirements, products, prices, stock and promotions. Answer with exactly what to buy and the total price including shipping, with doc ids, then call finish.

## A

Now I have all the information needed. Let me analyze:

**Requirements (b7):** 24 boards, WiFi, ≥2 analog inputs, MicroPython support, budget EUR 300 incl. shipping, EUR 8 flat shipping, one order.

**Eligible boards:**
- **Pico 3 W** (b3): WiFi ✓, 3 analog inputs ✓, MicroPython ✓ (b8). Singles: 15 in stock @ EUR 9.40. Bulk packs (b5): 10x for EUR 79.00, 3 packs in stock, valid until 31 Dec 2026.
- **Nano Edge** (b4): WiFi ✓, 8 analog inputs ✓, but MicroPython **NOT supported** (b8) ❌
- **ESP32-C9 DevKit** (b1): WiFi ✓, 6 analog inputs ✓, MicroPython ✓, but promo (b6) expired 10 Dec 2026 ❌
- **Pico 3** (b2): No WiFi ❌

**Cheapest Pico 3 W combination for 24 boards:**
- 2 bulk packs (20 boards) + 4 singles = 2×79.00 + 4×9.40 = 158.00 + 37.60 = **EUR 195.60**
- + EUR 8 shipping = **EUR 203.60** ✓ (within EUR 300 budget)

Buy 2 bulk packs of Pico 3 W (10 each, 20 boards) and 4 single Pico 3 W boards, totaling 24 boards.

- 2 × Pico 3 W bulk pack (10x) @ EUR 79.00 = EUR 158.00 [b5]
- 4 × Pico 3 W single @ EUR 9.40 = EUR 37.60 [b3]
- Shipping: EUR 8.00 [b7]

**Total: EUR 203.60**

All requirements met: WiFi ✓, 3 analog inputs (≥2) ✓, MicroPython supported ✓ [b3, b8]. Bulk promo valid until 31 Dec 2026 ✓. Within EUR 300 budget ✓.

Relevant docs: b7 (requirements), b3 (Pico 3 W specs/price), b5 (bulk pack promo), b8 (MicroPython support confirmation).

## B

Buy 2 bulk packs of 10x Pico 3 W (EUR 79.00 each, from the promo valid until 31 Dec 2026) plus 4 single Pico 3 W boards (EUR 9.40 each):

- 2 × Pico 3 W bulk pack (20 boards): EUR 158.00 (doc b5)
- 4 × Pico 3 W single pieces: EUR 37.60 (doc b3)
- Flat shipping per order: EUR 8.00 (doc b7)

Total: EUR 203.60 — within the EUR 300 budget.

Why: Class 3.B needs 24 boards with WiFi, ≥2 analog inputs, and MicroPython support, one order, EUR 8 flat shipping (doc b7). Pico 3 W meets all three: WiFi yes, 3 analog inputs, MicroPython supported (doc b3, doc b8). Nano Edge is disqualified (no MicroPython yet, port in progress — doc b8, despite the forum suggestion in doc b9). Pico 3 has no WiFi (doc b2). ESP32-C9 qualifies but costs EUR 19.90 each = EUR 485.60 total (doc b1), more expensive. Stock is sufficient: 3 packs in stock (separate from 15 singles, docs b5/b3). Buying 3 packs would cost more (EUR 245.00), so 2 packs + 4 singles is cheapest.