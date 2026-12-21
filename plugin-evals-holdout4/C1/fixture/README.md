# Pantry

Stock tracking for a small community food bank, run by volunteers from a shared
laptop.

    python3 pantry.py donate ITEM QTY   # record a donation
    python3 pantry.py take ITEM QTY     # record items handed out
    python3 pantry.py stock             # show every item and its count
    python3 pantry.py low               # items with fewer than 5 left

**Release:** depends on a volunteer recording a donation and then seeing the new
count in `stock`.
