# Rekenwerk voor de deadline-planner, apart van Flask zodat ik het makkelijk kan testen.

# aantal dagen tot de deadline, negatief = te laat
def dagen_over(deadline, vandaag):
    return (deadline - vandaag).days


# de status bepaalt de kleur op de pagina
def status(deadline, vandaag, klaar=False):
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


# tekst zoals 'vandaag', 'morgen', 'nog 5 dagen' of '2 dagen te laat'
def tekst_dagen(deadline, vandaag):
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
