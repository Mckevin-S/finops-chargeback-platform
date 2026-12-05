"""Conversion en euros avec cache SQLite des taux de change (taux du jour, sinon dernier taux connu)."""
from __future__ import annotations

import sqlite3
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

TAUX_INITIAUX = {"EUR": Decimal(1), "USD": Decimal("0.92"), "GBP": Decimal("1.17")}


class TauxIntrouvable(LookupError):
    pass


class CacheChange:
    def __init__(self, chemin: str = ":memory:"):
        self.cx = sqlite3.connect(chemin, check_same_thread=False)
        self.cx.execute("CREATE TABLE IF NOT EXISTS taux (devise TEXT, jour TEXT, vers_eur TEXT, "
                        "PRIMARY KEY (devise, jour))")
        for devise, taux in TAUX_INITIAUX.items():
            self.enregistrer(devise, date(2000, 1, 1), taux)

    def enregistrer(self, devise: str, jour: date, vers_eur: Decimal) -> None:
        self.cx.execute("INSERT OR REPLACE INTO taux VALUES (?, ?, ?)", (devise, jour.isoformat(), str(vers_eur)))
        self.cx.commit()

    def taux(self, devise: str, jour: date) -> Decimal:
        r = self.cx.execute("SELECT vers_eur FROM taux WHERE devise = ? AND jour <= ? ORDER BY jour DESC LIMIT 1",
                            (devise, jour.isoformat())).fetchone()
        if r is None:
            raise TauxIntrouvable(f"aucun taux pour {devise} au {jour}")
        return Decimal(r[0])

    def en_euros(self, montant: Decimal, devise: str, jour: date) -> Decimal:
        return (montant * self.taux(devise, jour)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
