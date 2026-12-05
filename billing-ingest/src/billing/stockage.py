"""Lignes de coût normalisées (SQLAlchemy) : PostgreSQL en production, SQLite en test."""
from __future__ import annotations

import os
from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Numeric, String, create_engine, func, select
from sqlalchemy.dialects.sqlite import insert as insert_sqlite
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from billing.focus import LigneFocus


class Base(DeclarativeBase):
    pass


class LigneCout(Base):
    __tablename__ = "ligne_cout"

    empreinte: Mapped[str] = mapped_column(String(64), primary_key=True)
    fournisseur: Mapped[str] = mapped_column(String(10), index=True)
    compte: Mapped[str] = mapped_column(String(80))
    service: Mapped[str] = mapped_column(String(120))
    ressource: Mapped[str] = mapped_column(String(400))
    region: Mapped[str] = mapped_column(String(40))
    date_facturation: Mapped[date] = mapped_column(Date, index=True)
    cout_origine: Mapped[Decimal] = mapped_column(Numeric(14, 4))
    devise: Mapped[str] = mapped_column(String(3))
    cout_eur: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    centre_cout: Mapped[str] = mapped_column(String(40), index=True)


def moteur(url: str | None = None):
    eng = create_engine(url or os.environ.get("BILLING_DB_URL", "sqlite:///billing.db"))
    Base.metadata.create_all(eng)
    return eng


def inserer(eng, lignes: list[tuple[LigneFocus, Decimal]]) -> int:
    """Insère en ignorant les lignes déjà importées ; renvoie le nombre de nouvelles lignes."""
    if not lignes:
        return 0
    valeurs = [{"empreinte": ln.empreinte(), "fournisseur": ln.fournisseur, "compte": ln.compte, "service": ln.service,
                "ressource": ln.ressource, "region": ln.region, "date_facturation": ln.date_facturation,
                "cout_origine": ln.cout_origine, "devise": ln.devise, "cout_eur": eur, "centre_cout": ln.centre_cout}
               for ln, eur in lignes]
    with Session(eng) as s:
        avant = s.scalar(select(func.count()).select_from(LigneCout))
        if eng.dialect.name == "sqlite":
            s.execute(insert_sqlite(LigneCout).values(valeurs).on_conflict_do_nothing())
        else:
            from sqlalchemy.dialects.postgresql import insert as insert_pg
            s.execute(insert_pg(LigneCout).values(valeurs).on_conflict_do_nothing())
        s.commit()
        return s.scalar(select(func.count()).select_from(LigneCout)) - avant


def consommation(eng, mois: str, centre: str | None = None) -> dict[str, Decimal]:
    annee, m = (int(x) for x in mois.split("-"))
    debut = date(annee, m, 1)
    fin = date(annee + (m == 12), m % 12 + 1, 1)
    q = (select(LigneCout.centre_cout, func.sum(LigneCout.cout_eur))
         .where(LigneCout.date_facturation >= debut, LigneCout.date_facturation < fin)
         .group_by(LigneCout.centre_cout))
    if centre:
        q = q.where(LigneCout.centre_cout == centre)
    with Session(eng) as s:
        return {c: Decimal(str(t)).quantize(Decimal("0.01")) for c, t in s.execute(q)}


def couts_journaliers(eng, mois: str, centre: str) -> list[float]:
    """Coût de chaque jour écoulé du mois (0 pour un jour sans ligne), jusqu'au dernier jour facturé."""
    annee, m = (int(x) for x in mois.split("-"))
    debut = date(annee, m, 1)
    fin = date(annee + (m == 12), m % 12 + 1, 1)
    q = (select(LigneCout.date_facturation, func.sum(LigneCout.cout_eur))
         .where(LigneCout.centre_cout == centre, LigneCout.date_facturation >= debut, LigneCout.date_facturation < fin)
         .group_by(LigneCout.date_facturation))
    with Session(eng) as s:
        par_jour = {d.day: float(v) for d, v in s.execute(q)}
    return [par_jour.get(j, 0.0) for j in range(1, max(par_jour, default=0) + 1)]


def _bornes(mois: str) -> tuple[date, date]:
    annee, m = (int(x) for x in mois.split("-"))
    return date(annee, m, 1), date(annee + (m == 12), m % 12 + 1, 1)


def cout_par_service(eng, mois: str, centre: str) -> dict[tuple[str, str], Decimal]:
    debut, fin = _bornes(mois)
    q = (select(LigneCout.fournisseur, LigneCout.service, func.sum(LigneCout.cout_eur))
         .where(LigneCout.centre_cout == centre, LigneCout.date_facturation >= debut, LigneCout.date_facturation < fin)
         .group_by(LigneCout.fournisseur, LigneCout.service))
    with Session(eng) as s:
        return {(f, sv): Decimal(str(v)).quantize(Decimal("0.01")) for f, sv, v in s.execute(q)}
