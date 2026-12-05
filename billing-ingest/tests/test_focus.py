from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from billing.change import CacheChange, TauxIntrouvable
from billing.focus import FormatInvalide, lire_aws_cur, lire_azure, lire_gcp

EX = Path(__file__).parent / "exemples"


def test_aws_cur_normalise_et_etiquette_en_majuscules():
    ln = lire_aws_cur((EX / "aws_cur.csv").read_text())
    assert len(ln) == 3
    assert ln[0].fournisseur == "AWS" and ln[0].centre_cout == "CREDIT" and ln[0].devise == "USD"
    assert ln[1].centre_cout == "NON-ATTRIBUE"
    assert ln[0].date_facturation == date(2027, 3, 1)


def test_azure_et_gcp():
    az = lire_azure((EX / "azure.csv").read_text())
    assert [x.centre_cout for x in az] == ["MARCHES", "NON-ATTRIBUE"]
    gcp = lire_gcp((EX / "gcp.jsonl").read_text())
    assert len(gcp) == 2 and gcp[0].cout_origine == Decimal("12.345") and gcp[0].centre_cout == "CREDIT"


def test_empreinte_stable():
    a = lire_aws_cur((EX / "aws_cur.csv").read_text())
    b = lire_aws_cur((EX / "aws_cur.csv").read_text())
    assert [x.empreinte() for x in a] == [x.empreinte() for x in b]
    assert len({x.empreinte() for x in a}) == 3


def test_formats_invalides():
    with pytest.raises(FormatInvalide, match="colonne AWS CUR manquante"):
        lire_aws_cur("a,b\n1,2\n")
    with pytest.raises(FormatInvalide, match="montant illisible"):
        lire_aws_cur((EX / "aws_cur.csv").read_text().replace("100.00", "cent"))
    with pytest.raises(FormatInvalide):
        lire_gcp("{pas du json")


def test_change_au_centime_et_dernier_taux_connu():
    c = CacheChange()
    assert c.en_euros(Decimal("100.00"), "USD", date(2027, 3, 1)) == Decimal("92.00")
    c.enregistrer("USD", date(2027, 3, 15), Decimal("0.95"))
    assert c.en_euros(Decimal(10), "USD", date(2027, 3, 20)) == Decimal("9.50")
    assert c.en_euros(Decimal(10), "USD", date(2027, 3, 14)) == Decimal("9.20")
    with pytest.raises(TauxIntrouvable):
        c.en_euros(Decimal(1), "JPY", date(2027, 3, 1))
