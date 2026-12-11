"""Rekenwerk voor de deadline-planner, los van Flask zodat het makkelijk te testen is."""
from datetime import date


def dagen_over(deadline: date, vandaag: date) -> int:
    """Aantal dagen tot de deadline. Negatief betekent: te laat."""
    return (deadline - vandaag).days


def status(deadline: date, vandaag: date, klaar: bool = False) -> str:
    """Geeft een status terug die de pagina gebruikt voor de kleur."""
    if klaar:
        return "klaar"
    dagen = dagen_over(deadline, vandaag)
    if dagen < 0:
        return "te-laat"
    if dagen <= 3:
        return "dringend"
    if dagen <= 7:
        return "binnenkort"
    return "ok"


def tekst_dagen(deadline: date, vandaag: date) -> str:
    """Leesbare tekst zoals 'vandaag', 'morgen', 'nog 5 dagen' of '2 dagen te laat'."""
    dagen = dagen_over(deadline, vandaag)
    if dagen == 0:
        return "vandaag"
    if dagen == 1:
        return "morgen"
    if dagen > 1:
        return f"nog {dagen} dagen"
    if dagen == -1:
        return "1 dag te laat"
    return f"{-dagen} dagen te laat"
