# Geometry and inset debug

- World geometry is unchanged from accepted reportv0.2.
- World-to-screen scale is derived once from base camera width and target occupancy.
- The inset maps each discrepancy vertex relative to the ideal line `y=5x/13`: `y' = 5x/13 + 5(y-5x/13)`.
- This preserves the shared endpoints, exaggerates only deviation, and is explicitly labeled `×5`.
- The actual sliver used for the hole transformation remains the unmodified area-1 polygon.
