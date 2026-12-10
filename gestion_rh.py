import csv
import json
import os
import re
from datetime import datetime, timedelta


# ==============================================================================
# 1. FONCTIONS DE VALIDATION
# ==============================================================================

def verifier_date(texte_date):
    """Vérifie le format JJ/MM/AAAA et retourne un objet datetime."""
    try:
        return datetime.strptime(texte_date.strip(), "%d/%m/%Y")
    except ValueError:
        raise ValueError(f"Date invalide : '{texte_date}'. Format attendu : JJ/MM/AAAA.")


def verifier_email(email):
    """Vérifie le format d'un email et le retourne en minuscules."""
    modele = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    email_propre = email.strip().lower()
    if not re.match(modele, email_propre):
        raise ValueError(f"Email invalide : '{email}'.")
    return email_propre


'''
--- TEST : verifier_date() et verifier_email() ---
Entrées :
  print(verifier_date("10/12/2026").strftime("%d/%m/%Y"))
  print(verifier_email("Bilel@Entreprise.tn"))
Résultat attendu :
  10/12/2026
  bilel@entreprise.tn
'''


# ==============================================================================
# 2. CLASSE EMPLOYE
# ==============================================================================

class Employe:
    def __init__(
        self,
        id_employe,
        nom,
        prenom,
        email,
        telephone,
        date_naissance,
        poste,
        departement,
        date_embauche,
        salaire,
        statut="actif",
        solde_conges=20,
    ):
        verifier_date(date_naissance)
        verifier_date(date_embauche)
        if float(salaire) < 0:
            raise ValueError("Le salaire ne peut pas être négatif.")
        if statut.strip().lower() not in ("actif", "inactif"):
            raise ValueError("Le statut doit être 'actif' ou 'inactif'.")

        self.id_employe = int(id_employe)
        self.nom = nom.strip()
        self.prenom = prenom.strip()
        self.email = verifier_email(email)
        self.telephone = telephone.strip()
        self.date_naissance = date_naissance.strip()
        self.poste = poste.strip()
        self.departement = departement.strip()
        self.date_embauche = date_embauche.strip()
        self.salaire = float(salaire)
        self.statut = statut.strip().lower()
        self.solde_conges = int(solde_conges)

    def to_dict(self):
        return {
            "id_employe": self.id_employe,
            "nom": self.nom,
            "prenom": self.prenom,
            "email": self.email,
            "telephone": self.telephone,
            "date_naissance": self.date_naissance,
            "poste": self.poste,
            "departement": self.departement,
            "date_embauche": self.date_embauche,
            "salaire": self.salaire,
            "statut": self.statut,
            "solde_conges": self.solde_conges,
        }

    @classmethod
    def from_dict(cls, d):
        return cls(
            id_employe=d["id_employe"],
            nom=d["nom"],
            prenom=d["prenom"],
            email=d["email"],
            telephone=d.get("telephone", ""),
            date_naissance=d["date_naissance"],
            poste=d["poste"],
            departement=d["departement"],
            date_embauche=d["date_embauche"],
            salaire=d["salaire"],
            statut=d.get("statut", "actif"),
            solde_conges=d.get("solde_conges", 20),
        )

    def __str__(self):
        return (
            f"[{self.id_employe}] {self.prenom} {self.nom} | Poste: {self.poste} | "
            f"Dépt: {self.departement} | Statut: {self.statut} | Solde: {self.solde_conges}j"
        )


'''
--- TEST : Classe Employe ---
Entrées :
  emp = Employe(1, "Yengui", "Bilel", "bilel@rh.tn", "20111222", "15/06/2005", "Data Eng", "Data", "15/12/2025", 2500)
  print(emp)
Résultat attendu :
  [1] Bilel Yengui | Poste: Data Eng | Dépt: Data | Statut: actif | Solde: 20j
'''


# ==============================================================================
# 3. CLASSE CONGE
# ==============================================================================

class Conge:
    TYPES = ("annuel", "maladie", "exceptionnel")
    STATUTS = ("en attente", "validé", "refusé")

    def __init__(self, id_conge, id_employe, date_debut, date_fin, type_conge, statut="en attente"):
        d1 = verifier_date(date_debut)
        d2 = verifier_date(date_fin)
        if d2 < d1:
            raise ValueError("La date de fin doit être après ou égale à la date de début.")
        if type_conge.strip().lower() not in self.TYPES:
            raise ValueError("Type invalide (annuel, maladie, exceptionnel).")
        if statut.strip().lower() not in self.STATUTS:
            raise ValueError("Statut de congé invalide.")

        self.id_conge = int(id_conge)
        self.id_employe = int(id_employe)
        self.date_debut = date_debut.strip()
        self.date_fin = date_fin.strip()
        self.type_conge = type_conge.strip().lower()
        self.statut = statut.strip().lower()

    def nb_jours(self):
        d1 = verifier_date(self.date_debut)
        d2 = verifier_date(self.date_fin)
        return (d2 - d1).days + 1

    def to_dict(self):
        return {
            "id_conge": self.id_conge,
            "id_employe": self.id_employe,
            "date_debut": self.date_debut,
            "date_fin": self.date_fin,
            "type_conge": self.type_conge,
            "statut": self.statut,
        }

    @classmethod
    def from_dict(cls, d):
        return cls(
            id_conge=d["id_conge"],
            id_employe=d["id_employe"],
            date_debut=d["date_debut"],
            date_fin=d["date_fin"],
            type_conge=d["type_conge"],
            statut=d.get("statut", "en attente"),
        )

    def __str__(self):
        return (
            f"Congé #{self.id_conge} (Employé #{self.id_employe}) : "
            f"{self.date_debut} au {self.date_fin} ({self.nb_jours()}j) | {self.type_conge} | {self.statut}"
        )


'''
--- TEST : Classe Conge ---
Entrées :
  c = Conge(1, 1, "10/07/2026", "12/07/2026", "annuel")
  print(c)
  print("Durée :", c.nb_jours())
Résultat attendu :
  Congé #1 (Employé #1) : 10/07/2026 au 12/07/2026 (3j) | annuel | en attente
  Durée : 3
'''


# ==============================================================================
# 4. CLASSE EVALUATION
# ==============================================================================

class Evaluation:
    def __init__(self, id_evaluation, id_employe, date_evaluation, notes, commentaire):
        verifier_date(date_evaluation)
        if not notes:
            raise ValueError("Au moins une note est requise.")
        for critere, note in notes.items():
            if not (0 <= float(note) <= 20):
                raise ValueError(f"La note pour '{critere}' doit être entre 0 et 20.")

        self.id_evaluation = int(id_evaluation)
        self.id_employe = int(id_employe)
        self.date_evaluation = date_evaluation.strip()
        self.notes = {k: float(v) for k, v in notes.items()}
        self.commentaire = commentaire.strip()

    def moyenne(self):
        return round(sum(self.notes.values()) / len(self.notes), 2)

    def to_dict(self):
        return {
            "id_evaluation": self.id_evaluation,
            "id_employe": self.id_employe,
            "date_evaluation": self.date_evaluation,
            "notes": self.notes,
            "commentaire": self.commentaire,
        }

    @classmethod
    def from_dict(cls, d):
        notes_val = d.get("notes") if "notes" in d else d.get("notes_criteres", {})
        return cls(
            id_evaluation=d["id_evaluation"],
            id_employe=d["id_employe"],
            date_evaluation=d["date_evaluation"],
            notes=notes_val,
            commentaire=d.get("commentaire", ""),
        )

    def __str__(self):
        return (
            f"Éval #{self.id_evaluation} (Employé #{self.id_employe}, {self.date_evaluation}) : "
            f"Moyenne {self.moyenne()}/20 - {self.commentaire}"
        )


'''
--- TEST : Classe Evaluation ---
Entrées :
  ev = Evaluation(1, 1, "01/12/2026", {"qualite": 16, "ponctualite": 18}, "Très bien")
  print(ev.moyenne())
Résultat attendu :
  17.0
'''


# ==============================================================================
# 5. CLASSE FORMATION
# ==============================================================================

class Formation:
    STATUTS_SUIVI = ("À faire", "Complétée", "En attente de validation")

    def __init__(self, id_formation, nom, date_formation, duree_heures, formateur, inscrits=None):
        verifier_date(date_formation)
        if float(duree_heures) <= 0:
            raise ValueError("La durée doit être supérieure à 0.")

        self.id_formation = int(id_formation)
        self.nom = nom.strip()
        self.date_formation = date_formation.strip()
        self.duree_heures = float(duree_heures)
        self.formateur = formateur.strip()
        self.inscrits = inscrits if inscrits is not None else {}

    def inscrire(self, id_employe):
        self.inscrits[str(id_employe)] = "À faire"

    def changer_statut(self, id_employe, statut):
        cle = str(id_employe)
        if cle not in self.inscrits:
            raise LookupError("Employé non inscrit à cette formation.")
        if statut not in self.STATUTS_SUIVI:
            raise ValueError(f"Statut invalide. Choisir parmi : {self.STATUTS_SUIVI}")
        self.inscrits[cle] = statut

    def to_dict(self):
        return {
            "id_formation": self.id_formation,
            "nom": self.nom,
            "date_formation": self.date_formation,
            "duree_heures": self.duree_heures,
            "formateur": self.formateur,
            "inscrits": self.inscrits,
        }

    @classmethod
    def from_dict(cls, d):
        inscrits_val = d.get("inscrits") if "inscrits" in d else d.get("inscriptions", {})
        return cls(
            id_formation=d["id_formation"],
            nom=d["nom"],
            date_formation=d["date_formation"],
            duree_heures=d["duree_heures"],
            formateur=d["formateur"],
            inscrits=inscrits_val,
        )

    def __str__(self):
        return (
            f"Formation #{self.id_formation} : {self.nom} ({self.date_formation}, {self.duree_heures}h) "
            f"| Formateur: {self.formateur}"
        )


'''
--- TEST : Classe Formation ---
Entrées :
  f = Formation(1, "Python", "10/11/2026", 12, "M. Ali")
  f.inscrire(1)
  f.changer_statut(1, "Complétée")
  print(f.inscrits)
Résultat attendu :
  {'1': 'Complétée'}
'''


# ==============================================================================
# 6. CLASSE MESSAGE
# ==============================================================================

class Message:
    def __init__(self, id_message, expediteur, type_dest, valeur_dest, texte, date_envoi=None, lu=False):
        if type_dest not in ("employe", "departement"):
            raise ValueError("Type destinataire : 'employe' ou 'departement'.")

        self.id_message = int(id_message)
        self.expediteur = expediteur.strip()
        self.type_dest = type_dest
        self.valeur_dest = str(valeur_dest).strip()
        self.texte = texte.strip()
        self.date_envoi = date_envoi or datetime.now().strftime("%d/%m/%Y %H:%M")
        self.lu = bool(lu)

    def marquer_lu(self):
        self.lu = True

    def marquer_non_lu(self):
        self.lu = False

    def to_dict(self):
        return {
            "id_message": self.id_message,
            "expediteur": self.expediteur,
            "type_dest": self.type_dest,
            "valeur_dest": self.valeur_dest,
            "texte": self.texte,
            "date_envoi": self.date_envoi,
            "lu": self.lu,
        }

    @classmethod
    def from_dict(cls, d):
        return cls(
            id_message=d["id_message"],
            expediteur=d["expediteur"],
            type_dest=d["type_dest"],
            valeur_dest=d["valeur_dest"],
            texte=d.get("texte", d.get("contenu", "")),
            date_envoi=d.get("date_envoi"),
            lu=d.get("lu", False),
        )

    def __str__(self):
        etat = "LU" if self.lu else "NON LU"
        return (
            f"[{etat}] #{self.id_message} de {self.expediteur} "
            f"-> {self.type_dest}:{self.valeur_dest} : {self.texte}"
        )


'''
--- TEST : Classe Message ---
Entrées :
  m = Message(1, "RH", "departement", "Data", "Bonjour l'équipe")
  m.marquer_lu()
  print(m.lu)
Résultat attendu :
  True
'''


# ==============================================================================
# 7. CLASSE GESTIONNAIRE RH (DONNÉES SUR donnees_rh.json + MÉTIER)
# ==============================================================================

class GestionnaireRH:
    def __init__(self, nom_fichier="donnees_rh.json", max_absents_dept=1):
        dossier = os.path.dirname(os.path.abspath(__file__))
        self.chemin_json = os.path.join(dossier, nom_fichier)
        self.max_absents_dept = max_absents_dept

        self.employes = []
        self.conges = []
        self.evaluations = []
        self.formations = []
        self.messages = []

        if not os.path.exists(self.chemin_json):
            self.sauvegarder()
        else:
            self.charger()

    def _prochain_id(self, liste, nom_attribut):
        if not liste:
            return 1
        return max(getattr(item, nom_attribut) for item in liste) + 1

    def sauvegarder(self):
        donnees = {
            "employes": [e.to_dict() for e in self.employes],
            "conges": [c.to_dict() for c in self.conges],
            "evaluations": [ev.to_dict() for ev in self.evaluations],
            "formations": [f.to_dict() for f in self.formations],
            "messages": [m.to_dict() for m in self.messages],
        }
        with open(self.chemin_json, "w", encoding="utf-8") as f:
            json.dump(donnees, f, indent=4, ensure_ascii=False)

    def charger(self):
        with open(self.chemin_json, "r", encoding="utf-8") as f:
            donnees = json.load(f)
        self.employes = [Employe.from_dict(d) for d in donnees.get("employes", [])]
        self.conges = [Conge.from_dict(d) for d in donnees.get("conges", [])]
        self.evaluations = [Evaluation.from_dict(d) for d in donnees.get("evaluations", [])]
        self.formations = [Formation.from_dict(d) for d in donnees.get("formations", [])]
        self.messages = [Message.from_dict(d) for d in donnees.get("messages", [])]

    def trouver_employe(self, id_employe):
        for e in self.employes:
            if e.id_employe == int(id_employe):
                return e
        raise LookupError(f"Employé #{id_employe} introuvable.")

    def ajouter_employe(
        self, nom, prenom, email, telephone, date_naissance,
        poste, departement, date_embauche, salaire, statut="actif"
    ):
        emp = Employe(
            self._prochain_id(self.employes, "id_employe"),
            nom, prenom, email, telephone, date_naissance,
            poste, departement, date_embauche, salaire, statut
        )
        self.employes.append(emp)
        self.sauvegarder()
        return emp

    def modifier_employe(self, id_employe, poste=None, departement=None, salaire=None, statut=None):
        emp = self.trouver_employe(id_employe)
        if poste:
            emp.poste = poste.strip()
        if departement:
            emp.departement = departement.strip()
        if salaire is not None:
            if float(salaire) < 0:
                raise ValueError("Salaire négatif interdit.")
            emp.salaire = float(salaire)
        if statut:
            if statut.strip().lower() not in ("actif", "inactif"):
                raise ValueError("Statut invalide.")
            emp.statut = statut.strip().lower()
        self.sauvegarder()
        return emp

    def supprimer_employe(self, id_employe, confirme=False):
        emp = self.trouver_employe(id_employe)
        if not confirme:
            raise PermissionError("Suppression annulée (confirmation non validée).")
        self.employes.remove(emp)
        self.sauvegarder()
        return True

    def filtrer_employes(self, mot_cle="", departement="", poste="", statut=""):
        res = self.employes
        if mot_cle:
            mc = mot_cle.strip().lower()
            res = [e for e in res if mc in e.nom.lower() or mc in e.prenom.lower() or mc in e.email.lower()]
        if departement:
            res = [e for e in res if e.departement.lower() == departement.strip().lower()]
        if poste:
            res = [e for e in res if e.poste.lower() == poste.strip().lower()]
        if statut:
            res = [e for e in res if e.statut.lower() == statut.strip().lower()]
        return res

    def demander_conge(self, id_employe, date_debut, date_fin, type_conge):
        emp = self.trouver_employe(id_employe)
        c = Conge(self._prochain_id(self.conges, "id_conge"), id_employe, date_debut, date_fin, type_conge)
        if c.type_conge == "annuel" and c.nb_jours() > emp.solde_conges:
            c.statut = "refusé"
            self.conges.append(c)
            self.sauvegarder()
            raise ValueError(f"Congé refusé : {c.nb_jours()}j demandés > {emp.solde_conges}j disponibles.")
        self.conges.append(c)
        self.sauvegarder()
        return c

    def traiter_conge(self, id_conge, valider=True):
        c = next((x for x in self.conges if x.id_conge == int(id_conge)), None)
        if not c:
            raise LookupError(f"Congé #{id_conge} introuvable.")
        emp = self.trouver_employe(c.id_employe)

        if not valider:
            c.statut = "refusé"
            self.sauvegarder()
            return c, []

        if c.type_conge == "annuel" and c.nb_jours() > emp.solde_conges:
            c.statut = "refusé"
            self.sauvegarder()
            raise ValueError("Solde de congés insuffisant.")

        avertissements = []
        d1 = verifier_date(c.date_debut)
        d2 = verifier_date(c.date_fin)
        jour = d1
        while jour <= d2:
            absents = []
            for autre in self.conges:
                if autre.statut == "validé":
                    emp_autre = self.trouver_employe(autre.id_employe)
                    a1 = verifier_date(autre.date_debut)
                    a2 = verifier_date(autre.date_fin)
                    if emp_autre.departement.lower() == emp.departement.lower() and a1 <= jour <= a2:
                        absents.append(f"{emp_autre.prenom} {emp_autre.nom}")
            nom_cible = f"{emp.prenom} {emp.nom}"
            if nom_cible not in absents:
                absents.append(nom_cible)
            if len(absents) > self.max_absents_dept:
                avertissements.append(
                    f"Attention le {jour.strftime('%d/%m/%Y')} ({emp.departement}) : "
                    f"{len(absents)} absents en même temps ({', '.join(absents)})."
                )
            jour += timedelta(days=1)

        c.statut = "validé"
        if c.type_conge == "annuel":
            emp.solde_conges -= c.nb_jours()
        self.sauvegarder()
        return c, avertissements

    def calendrier_absences(self, mois, annee, departement=""):
        res = []
        for c in self.conges:
            if c.statut != "validé":
                continue
            d1 = verifier_date(c.date_debut)
            d2 = verifier_date(c.date_fin)
            if (d1.year == int(annee) and d1.month == int(mois)) or (d2.year == int(annee) and d2.month == int(mois)):
                if departement:
                    emp = self.trouver_employe(c.id_employe)
                    if emp.departement.lower() != departement.strip().lower():
                        continue
                res.append(c)
        return res

    def ajouter_evaluation(self, id_employe, date_evaluation, notes, commentaire):
        self.trouver_employe(id_employe)
        ev = Evaluation(
            self._prochain_id(self.evaluations, "id_evaluation"),
            id_employe, date_evaluation, notes, commentaire
        )
        self.evaluations.append(ev)
        self.sauvegarder()
        return ev

    def moyennes_par_poste(self):
        groupes = {}
        for ev in self.evaluations:
            emp = self.trouver_employe(ev.id_employe)
            groupes.setdefault(emp.poste, []).append(ev.moyenne())
        return {poste: round(sum(vals) / len(vals), 2) for poste, vals in groupes.items()}

    def ajouter_formation(self, nom, date_formation, duree_heures, formateur):
        f = Formation(
            self._prochain_id(self.formations, "id_formation"),
            nom, date_formation, duree_heures, formateur
        )
        self.formations.append(f)
        self.sauvegarder()
        return f

    def trouver_formation(self, id_formation):
        for f in self.formations:
            if f.id_formation == int(id_formation):
                return f
        raise LookupError(f"Formation #{id_formation} inexistante.")

    def inscrire_formation(self, id_formation, id_employe):
        f = self.trouver_formation(id_formation)
        self.trouver_employe(id_employe)
        f.inscrire(id_employe)
        self.sauvegarder()

    def statut_formation(self, id_formation, id_employe, statut):
        f = self.trouver_formation(id_formation)
        f.changer_statut(id_employe, statut)
        self.sauvegarder()

    def sans_formation_1_an(self, date_ref=None):
        ref = verifier_date(date_ref) if date_ref else datetime.now()
        limite = ref - timedelta(days=365)
        liste = []
        for emp in self.employes:
            a_formation = False
            for f in self.formations:
                if f.inscrits.get(str(emp.id_employe)) == "Complétée":
                    if verifier_date(f.date_formation) >= limite:
                        a_formation = True
                        break
            if not a_formation:
                liste.append(emp)
        return liste

    def envoyer_message(self, expediteur, type_dest, valeur_dest, texte):
        if type_dest == "employe":
            self.trouver_employe(int(valeur_dest))
        m = Message(
            self._prochain_id(self.messages, "id_message"),
            expediteur, type_dest, valeur_dest, texte
        )
        self.messages.append(m)
        self.sauvegarder()
        return m

    def voir_messages(self, id_employe):
        emp = self.trouver_employe(id_employe)
        return [
            m for m in self.messages
            if (m.type_dest == "employe" and m.valeur_dest == str(id_employe))
            or (m.type_dest == "departement" and m.valeur_dest.lower() == emp.departement.lower())
        ]

    def alertes(self, date_ref=None):
        ref = verifier_date(date_ref) if date_ref else datetime.now()
        liste_alertes = []

        for emp in self.employes:
            emb = verifier_date(emp.date_embauche)
            try:
                prochaine = emb.replace(year=ref.year)
            except ValueError:
                prochaine = emb.replace(year=ref.year, day=28)
            if prochaine < ref:
                prochaine = prochaine.replace(year=ref.year + 1)
            ecart = (prochaine - ref).days
            if 0 <= ecart <= 7:
                liste_alertes.append(f"[ÉVALUATION <= 7j] {emp.prenom} {emp.nom} le {prochaine.strftime('%d/%m/%Y')}")

        en_attente = [c for c in self.conges if c.statut == "en attente"]
        if en_attente:
            liste_alertes.append(f"[CONGÉS] {len(en_attente)} demande(s) en attente.")

        for emp in self.sans_formation_1_an(ref.strftime("%d/%m/%Y")):
            liste_alertes.append(f"[FORMATION > 1 AN] {emp.prenom} {emp.nom}")

        return liste_alertes

    def taux_absenteisme(self, jours_ouvres=22):
        depts = {e.departement for e in self.employes}
        taux = {}
        for d in depts:
            emps = [e for e in self.employes if e.departement == d]
            jours_abs = sum(
                c.nb_jours() for c in self.conges
                if c.statut == "validé" and self.trouver_employe(c.id_employe).departement == d
            )
            total_jours = len(emps) * jours_ouvres
            taux[d] = round((jours_abs / total_jours) * 100, 2) if total_jours else 0.0
        return taux

    def exporter_rapport(self, format_fichier="txt"):
        taux = self.taux_absenteisme()
        moyennes = self.moyennes_par_poste()
        sans_form = self.sans_formation_1_an()
        dossier = os.path.dirname(self.chemin_json)

        if format_fichier.strip().lower() == "csv":
            nom_sortie = os.path.join(dossier, "rapport_rh.csv")
            with open(nom_sortie, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f, delimiter=";")
                w.writerow([
                    "ID", "Nom", "Prénom", "Département", "Poste", "Statut",
                    "Absentéisme (%)", "Moyenne poste", "Sans formation > 1 an"
                ])
                ids_sans_form = {e.id_employe for e in sans_form}
                for e in self.employes:
                    w.writerow([
                        e.id_employe, e.nom, e.prenom, e.departement, e.poste, e.statut,
                        taux.get(e.departement, 0.0),
                        moyennes.get(e.poste, "N/A"),
                        "Oui" if e.id_employe in ids_sans_form else "Non",
                    ])
            return nom_sortie

        nom_sortie = os.path.join(dossier, "rapport_rh.txt")
        lignes = ["=== RAPPORT RH ===", "\nTaux d'absentéisme :"]
        for d, v in taux.items():
            lignes.append(f"- {d} : {v}%")
        lignes.append("\nMoyenne par poste :")
        for p, m in moyennes.items():
            lignes.append(f"- {p} : {m}/20")
        lignes.append("\nSans formation depuis 1 an :")
        lignes.extend([f"- {e.prenom} {e.nom}" for e in sans_form] or ["- Aucun"])
        with open(nom_sortie, "w", encoding="utf-8") as f:
            f.write("\n".join(lignes))
        return nom_sortie


'''
--- TEST : Classe GestionnaireRH ---
Entrées :
  g = GestionnaireRH("test_simple.json", max_absents_dept=1)
  e1 = g.ajouter_employe("Yengui", "Bilel", "bilel@rh.tn", "20111222", "15/06/2005", "Data Eng", "Data", "15/12/2025", 2500)
  e2 = g.ajouter_employe("Naifar", "Hedi", "hedi@rh.tn", "22333444", "20/03/2004", "Data Eng", "Data", "01/03/2025", 2200)
  c1 = g.demander_conge(e1.id_employe, "10/08/2026", "11/08/2026", "annuel")
  g.traiter_conge(c1.id_conge, valider=True)
  c2 = g.demander_conge(e2.id_employe, "11/08/2026", "12/08/2026", "annuel")
  _, alerts = g.traiter_conge(c2.id_conge, valider=True)
  print("Alertes chevauchement :", len(alerts))
  print("Moyenne poste :", g.moyennes_par_poste())
Résultat attendu :
  Alertes chevauchement : 1
  Moyenne poste : {}
'''


# ==============================================================================
# 8. MENU PRINCIPAL
# ==============================================================================

def menu():
    g = GestionnaireRH()
    print("Fichier JSON utilisé :", g.chemin_json)

    while True:
        print("\n--- GESTION RH ---")
        print("1. Ajouter un employé")
        print("2. Rechercher / filtrer des employés")
        print("3. Modifier un employé")
        print("4. Supprimer un employé")
        print("5. Demander un congé")
        print("6. Valider ou refuser un congé")
        print("7. Calendrier des absences d'un mois")
        print("8. Créer une évaluation annuelle")
        print("9. Formations (ajouter / inscrire / statut)")
        print("10. Messages internes (envoyer / lire)")
        print("11. Afficher les alertes")
        print("12. Exporter un rapport (txt / csv)")
        print("13. Quitter")

        choix = input("Choix : ").strip()
        try:
            if choix == "1":
                emp = g.ajouter_employe(
                    input("Nom : "),
                    input("Prénom : "),
                    input("Email : "),
                    input("Téléphone : "),
                    input("Date naissance (JJ/MM/AAAA) : "),
                    input("Poste : "),
                    input("Département : "),
                    input("Date embauche (JJ/MM/AAAA) : "),
                    float(input("Salaire : ") or 0),
                    input("Statut (actif/inactif) [actif] : ") or "actif",
                )
                print("Ajouté :", emp)

            elif choix == "2":
                liste = g.filtrer_employes(
                    input("Mot-clé (nom/prénom/email, vide = tout) : "),
                    input("Département (vide = tout) : "),
                    input("Poste (vide = tout) : "),
                    input("Statut (vide = tout) : "),
                )
                for e in liste:
                    print(e)
                if not liste:
                    print("Aucun employé.")

            elif choix == "3":
                id_e = int(input("ID employé : "))
                poste = input("Nouveau poste (vide = garder) : ") or None
                dept = input("Nouveau département (vide = garder) : ") or None
                sal_txt = input("Nouveau salaire (vide = garder) : ")
                sal = float(sal_txt) if sal_txt else None
                statut = input("Nouveau statut (vide = garder) : ") or None
                print("Modifié :", g.modifier_employe(id_e, poste, dept, sal, statut))

            elif choix == "4":
                id_e = int(input("ID employé : "))
                conf = input("Confirmer la suppression (oui/non) : ").strip().lower() == "oui"
                g.supprimer_employe(id_e, confirme=conf)
                print("Supprimé.")

            elif choix == "5":
                c = g.demander_conge(
                    int(input("ID employé : ")),
                    input("Date début (JJ/MM/AAAA) : "),
                    input("Date fin (JJ/MM/AAAA) : "),
                    input("Type (annuel/maladie/exceptionnel) : "),
                )
                print("Demande créée :", c)

            elif choix == "6":
                for c in g.conges:
                    print(c)
                id_c = int(input("ID congé : "))
                val = input("Valider ? (oui/non) : ").strip().lower() == "oui"
                c, alerts = g.traiter_conge(id_c, valider=val)
                print("Statut :", c)
                for a in alerts:
                    print(a)

            elif choix == "7":
                absences = g.calendrier_absences(
                    int(input("Mois (1-12) : ")),
                    int(input("Année : ")),
                    input("Département (vide = tous) : "),
                )
                for a in absences:
                    print(a)
                if not absences:
                    print("Aucune absence validée.")

            elif choix == "8":
                ev = g.ajouter_evaluation(
                    int(input("ID employé : ")),
                    input("Date (JJ/MM/AAAA) : "),
                    {
                        "performance": float(input("Note performance (/20) : ")),
                        "assiduite": float(input("Note assiduité (/20) : ")),
                    },
                    input("Commentaire : "),
                )
                print("Évaluation ajoutée :", ev)

            elif choix == "9":
                print("a) Ajouter formation | b) Inscrire employé | c) Changer statut")
                op = input("Choix : ").strip().lower()
                if op == "a":
                    f = g.ajouter_formation(
                        input("Nom : "),
                        input("Date (JJ/MM/AAAA) : "),
                        float(input("Durée (heures) : ")),
                        input("Formateur : "),
                    )
                    print("Ajoutée :", f)
                elif op == "b":
                    g.inscrire_formation(int(input("ID formation : ")), int(input("ID employé : ")))
                    print("Inscrit.")
                elif op == "c":
                    g.statut_formation(
                        int(input("ID formation : ")),
                        int(input("ID employé : ")),
                        input("Statut (À faire / Complétée / En attente de validation) : "),
                    )
                    print("Statut mis à jour.")

            elif choix == "10":
                print("a) Envoyer | b) Lire messages")
                op = input("Choix : ").strip().lower()
                if op == "a":
                    m = g.envoyer_message(
                        input("Expéditeur : "),
                        input("Type (employe/departement) : "),
                        input("ID employé ou département : "),
                        input("Message : "),
                    )
                    print("Envoyé :", m)
                elif op == "b":
                    msgs = g.voir_messages(int(input("ID employé : ")))
                    for m in msgs:
                        print(m)
                    if msgs:
                        mid = input("ID message à marquer comme lu (vide = non) : ").strip()
                        if mid:
                            cible = next((x for x in msgs if x.id_message == int(mid)), None)
                            if cible:
                                cible.marquer_lu()
                                g.sauvegarder()
                                print("Marqué comme lu.")

            elif choix == "11":
                for al in g.alertes():
                    print(al)

            elif choix == "12":
                fmt = input("Format (txt/csv) : ").strip().lower()
                print("Fichier créé :", g.exporter_rapport(fmt))

            elif choix == "13":
                g.sauvegarder()
                print("Au revoir !")
                break

            else:
                print("Choix invalide.")

        except Exception as err:
            print("Erreur :", err)


if __name__ == "__main__":
    menu()
