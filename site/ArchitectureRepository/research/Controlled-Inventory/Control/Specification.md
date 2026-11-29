# Controlled Inventory — reference specification v1

## Mission
Allocate finite inventory to orders, fulfill or cancel reservations, replenish stock, and inspect state without changing it. This is an original experimental subject, not a KeepSafe derivative.

## Interface
Python standard library CLI; one JSON object per stdin line, one response per line. State starts empty per process and persists between requests in that process only. All success responses are {"ok":true}, except inspect which also returns products and orders. Errors are {"ok":false,"error":CODE} and leave state unchanged. Request fields are exact; unknown or missing fields, invalid IDs (nonempty strings required), non-integer quantities, booleans as quantities, and nonpositive quantities are invalid_request. Malformed JSON is invalid_request. Operations are case sensitive.

| Flow | Request fields besides op | Preconditions | State effect |
|--|--|--|--|
| F1 register | product, quantity | product absent | create product with available=quantity, reserved=0, fulfilled=0 |
| F2 reserve | order, product, quantity | order absent; product exists; available >= quantity | available decreases, reserved increases; order status reserved |
| F3 fulfill | order | order exists and reserved | reserved decreases, fulfilled increases; order status fulfilled |
| F4 cancel | order | order exists and reserved | reserved decreases, available increases; order status cancelled |
| F5 replenish | product, quantity | product exists | available increases |
| F6 inspect | none | none | returns products keyed by product ID with available, reserved, fulfilled; orders keyed by order ID with product, quantity, status; no mutation |

## Error precedence
After request shape and value validation: register duplicate => duplicate_product. Reserve checks duplicate_order, unknown_product, insufficient_inventory in that order. Fulfill/cancel check unknown_order then invalid_order_state. Replenish checks unknown_product. Unknown operation => invalid_request. IDs are never reused within a process. No partial operations.

## Invariants
I1 All quantities nonnegative integers. I2 For each product, available + reserved + fulfilled equals initial stock plus replenishments. I3 Reserved and fulfilled quantities equal sums of orders in corresponding states. I4 Orders transition only from absent to reserved to fulfilled or cancelled; terminal states immutable. I5 Cancel releases exactly the order quantity and fulfillment never releases it to availability. I6 Failed commands and inspection leave state unchanged. I7 Operations on one product do not affect another product's inventory. I8 State resets when a new process starts. No file/network effects.

## Research control
The specification and evaluator are operator-only control data. During acquisition, provide only the frozen Reference source or observable interface (separate conditions), never this specification or the qualification oracle. Freeze acquired claims before scoring against the control, including uncertainty and unsupported claims. Later reconstruction must receive acquired claims only, not original source or control answers. Composition and independent held-out qualification are subsequent experiments, not part of the reference baseline.
