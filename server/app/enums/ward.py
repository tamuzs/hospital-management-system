from enum import StrEnum


class Ward(StrEnum):
    ER = "ER"
    INTERNAL_A = "INTERNAL_A"
    INTERNAL_B = "INTERNAL_B"
    ICU = "ICU"
    SURGERY = "SURGERY"
    PEDIATRICS = "PEDIATRICS"


# Display names, used in timeline descriptions ("Admitted to Emergency (ER)"); the client has the same labels.
WARD_LABELS: dict[Ward, str] = {
    Ward.ER: "Emergency (ER)",
    Ward.INTERNAL_A: "Internal Medicine A",
    Ward.INTERNAL_B: "Internal Medicine B",
    Ward.ICU: "ICU",
    Ward.SURGERY: "Surgery / Post-Op",
    Ward.PEDIATRICS: "Pediatrics",
}
