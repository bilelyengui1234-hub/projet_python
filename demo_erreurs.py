from gestion_rh import GestionnaireRH


def lancer_demo_value_error():
    # Utilise un fichier JSON séparé pour ne pas salir donnees_rh.json pendant la démo
    g = GestionnaireRH("demo_temp.json", max_absents_dept=1)

    cas_tests = [
        (
            "1. Date invalide (employé)",
            lambda: g.ajouter_employe(
                "Ben Ali", "Sami", "sami@rh.tn", "20111222",
                "32/13/2026", "Dev", "Data", "01/09/2025", 2200
            ),
        ),
        (
            "2. Email invalide (employé)",
            lambda: g.ajouter_employe(
                "Ben Ali", "Sami", "sami-sans-arobase", "20111222",
                "10/05/2000", "Dev", "Data", "01/09/2025", 2200
            ),
        ),
        (
            "3. Salaire négatif (employé)",
            lambda: g.ajouter_employe(
                "Ben Ali", "Sami", "sami@rh.tn", "20111222",
                "10/05/2000", "Dev", "Data", "01/09/2025", -1500
            ),
        ),
        (
            "4. Statut employé invalide",
            lambda: g.ajouter_employe(
                "Ben Ali", "Sami", "sami@rh.tn", "20111222",
                "10/05/2000", "Dev", "Data", "01/09/2025", 2200, statut="absent"
            ),
        )
        
    ]

    print("=== DÉMO DES VALUEERROR (1 MIN) ===\n")
    for titre, action in cas_tests:
        try:
            action()
            print(f"{titre} -> Aucune erreur levée")
        except ValueError as e:
            print(f"{titre}\n   ValueError capturée : {e}\n")


if __name__ == "__main__":
    lancer_demo_value_error()
