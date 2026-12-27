"""Modèles des réponses de l'API mobile (``api.py``).

Ils décrivent le JSON que le serveur renvoie déjà ; ils ne le changent pas :
- chaque route les utilise avec ``response_model_exclude_unset=True`` : une clé absente du
  dictionnaire d'origine reste absente du JSON (pas de ``null`` ajouté) ;
- ``Nombre`` garde les entiers entiers (``3`` ne devient pas ``3.0``) ;
- les dictionnaires ouverts (fiche, consignes, résumé) acceptent des clés en plus.

L'app Expo génère ses types TypeScript depuis le schéma OpenAPI qui en découle
(``python -m bftsim3.exporter_openapi`` puis ``npm run types`` dans ``app-mobile``).
Test : ``tests/test_modeles_api.py`` compare le JSON avec et sans modèles.
"""

from __future__ import annotations

from typing import Any, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict

Nombre = Union[int, float]
StatutPlan = Literal["calcul", "pret", "echec"]


class _Ferme(BaseModel):
    model_config = ConfigDict(extra="forbid")


class _Ouvert(BaseModel):
    model_config = ConfigDict(extra="allow")


# --------------------------------------------------------------------------- accès
class Sante(_Ferme):
    etat: str
    api: int
    app_min: int


class DateServeur(_Ferme):
    date: str


class Moi(_Ferme):
    ferme: str
    ferme_id: int
    nom: Optional[str] = None


class Deliaison(_Ferme):
    delie: bool


# --------------------------------------------------------------------------- schémas
class ChampFiche(_Ferme):
    cle: str
    libelle: str
    groupe: str
    type: Literal["nombre", "entier", "booleen", "choix", "date", "texte"]
    unite: str = ""
    aide: str = ""
    defaut: Union[bool, int, float, str, None] = None
    mini: Optional[Nombre] = None
    maxi: Optional[Nombre] = None
    pas: Optional[Nombre] = None
    choix: list[tuple[str, str]] = []   # [valeur, libellé]


class Repere(_Ferme):
    """Repère d'alerte d'une grandeur (``terrain.reperes``) : alerte sous ``bas`` ou au-dessus de ``haut``."""
    libelle: str
    unite: str
    bas: Optional[Nombre] = None
    haut: Optional[Nombre] = None
    texte: str
    source: str


class SeuilMesure(_Ferme):
    """Seuil d'alerte d'une grandeur saisissable (sans libellé ni unité : ceux de la mesure)."""
    bas: Optional[Nombre] = None
    haut: Optional[Nombre] = None
    texte: str
    source: str


class Mesure(_Ferme):
    """Grandeur saisissable (``terrain.MESURES``) : bornes toujours présentes ; ``seuil``
    seulement pour les grandeurs qui ont un repère d'alerte."""
    cle: str
    libelle: str
    unite: str
    mini: Nombre
    maxi: Nombre
    pas: Nombre
    groupe: str
    aide: str = ""
    seuil: Optional[SeuilMesure] = None


# --------------------------------------------------------------------------- bassins
class Fiche(_Ouvert):
    """Fiche du bassin (``ferme.FICHE``) ; seuls les champs lus par l'app sont nommés."""
    nom: str
    mise_en_eau: str
    duree_j: int
    n_poissons: Optional[int] = None
    volume_m3: Optional[Nombre] = None
    monnaie: Optional[str] = None


class FicheCalageResume(_Ferme):
    """Fiche de calage du plan : nom et version seulement (les valeurs restent au serveur)."""
    nom: str
    version: int


class PlanResume(_Ferme):
    id: int
    statut: StatutPlan
    version: Optional[int] = None
    message: Optional[str] = None
    progression: Optional[Nombre] = None
    fiche_calage: Optional[FicheCalageResume] = None


class ResumeBassin(_Ferme):
    bassin: str
    nom: str
    fiche: Fiche
    monnaie: str
    jour: int
    archive_le: Optional[str] = None
    plan: Optional[PlanResume] = None


class CritereRecalage(_Ferme):
    cle: str
    libelle: str
    a: int
    faut: int


class Recalage(_Ferme):
    """R10 : assez de mesures pour caler le modèle ? et demande du responsable en attente."""
    pret: bool
    criteres: list[CritereRecalage]
    texte: str
    demande_le: Optional[str] = None


class PlanLigne(_Ferme):
    """Ligne ``plans_bassin`` (plan de référence)."""
    id: int
    bassin: str
    statut: StatutPlan
    reference: Optional[int] = None
    calcul_id: Optional[int] = None
    duree_d: Optional[int] = None
    cree_le: Optional[str] = None
    pret_le: Optional[str] = None
    message: Optional[str] = None
    progression: Optional[Nombre] = None
    empreinte_modele: Optional[str] = None
    fiche_calage: Optional[FicheCalageResume] = None
    version: Optional[int] = None


class Consigne(_Ouvert):
    """Consigne d'un jour (``ferme.construire_plan``) ; quantités facultatives en plus
    (``carbone_kg``, ``purge_m3``, ``sel_kg``, ``probiotique``…)."""
    j: int
    aliment_kg: Nombre
    repas: int
    aliment_par_repas_kg: Nombre
    heures_repas: list[str]
    carbone_source: Optional[str] = None


class Avertissement(_Ferme):
    """Ce que les chiffres du plan ne disent pas seuls (coupure, eau neuve, coûts oubliés…)."""
    cle: str
    niveau: Literal["important", "info"]
    titre: str
    texte: str


class ResumePlan(_Ouvert):
    aliment_total_kg: Optional[Nombre] = None
    biomasse_finale_kg: Optional[Nombre] = None
    fcr: Optional[Nombre] = None
    poids_final_g: Optional[Nombre] = None
    survie_pct: Optional[Nombre] = None
    marge: Optional[Nombre] = None
    libelle_marge: Optional[str] = None
    marges: dict[str, Optional[Nombre]] = {}       # prudent, prévu, bon
    marges_texte: str = ""
    monnaie: Optional[str] = None


Series = dict[str, list[Optional[Nombre]]]
Unites = dict[str, tuple[str, str]]   # clé → (libellé, unité)


Moment = Literal["matin", "midi", "soir"]
TypeTache = Literal["mesures", "repas", "apport", "releve"]


class Tache(_Ferme):
    """Tâche d'un jour (``ferme.taches``) : ``id`` stable, le même que dans l'app."""
    id: str
    moment: Moment
    heure: Optional[str] = None
    type: TypeTache
    titre: str
    quantite: Optional[Nombre] = None
    unite: str
    pourquoi: str
    cles: list[str]


class Prelevement(_Ferme):
    cle: str
    libelle: str
    unite: str
    quand: str
    si_fait: bool
    rappel: bool
    aide: str = ""
    mini: Nombre
    maxi: Nombre
    pas: Nombre


class Protocole(_Ferme):
    """Prélèvements du plan en forme compacte (F10) : voir ``ferme.protocole``."""
    probiotique_j: int
    cles: list[list[str]]
    mesures: dict[str, Prelevement]
    quand_rappel: str
    rappel: str


class ContenuPlan(_Ouvert):
    duree_d: int
    consignes: list[Consigne]
    taches: list[list[Tache]] = []
    protocole: Optional[Protocole] = None
    reperes: dict[str, Repere] = {}                # seuils propres au bassin (morts, MES)
    series: Series
    unites: Unites
    resume: ResumePlan
    avertissements: list[Avertissement] = []
    o2_horaire: list[list[Optional[float]]] = []   # R11 : 24 valeurs par jour (plans récents)


class Plan(_Ferme):
    plan: PlanLigne
    contenu: Optional[ContenuPlan] = None
    mise_en_eau: str


# --------------------------------------------------------------------------- journée
class PlanJour(_Ferme):
    id: int
    statut: StatutPlan
    message: Optional[str] = None
    version: Optional[int] = None


class Message(_Ouvert):
    """Ligne ``messages_bassin`` (``SELECT *``) : ouverte, une colonne ajoutée ne casse rien."""
    id: int
    bassin: str
    auteur: str
    texte: str
    cree_le: str
    statut: Literal["envoye", "lu", "fait"]
    lu_le: Optional[str] = None
    fait_le: Optional[str] = None
    reponse: str = ""
    repondu_le: Optional[str] = None
    reponse_vue: int = 1


class Journee(_Ferme):
    j: int
    date: str
    duree_d: int
    hors_cycle: bool
    plan: Optional[PlanJour] = None
    consignes: Optional[Consigne] = None
    prelevements: list[Prelevement]
    taches: list[Tache] = []
    o2_horaire: list[Optional[float]] = []          # R11 : O₂ prévu de 0 h à 23 h
    prevu: dict[str, Optional[Nombre]]
    saisi: dict[str, Optional[Nombre]]
    alertes: list[str]
    actions_alerte: list[str]
    rappels: list[str]
    reperes: dict[str, Repere] = {}                # seuils propres au bassin (morts, MES)
    messages: list[Message] = []


class JourneeEnregistree(Journee):
    enregistrees: int


# --------------------------------------------------------------------------- courbes
class PlanStatut(_Ferme):
    id: int
    statut: StatutPlan


class Comparaison(_Ferme):
    plan: Optional[PlanStatut] = None
    prevu: Optional[Series] = None
    unites: Unites
    resume: Optional[ResumePlan] = None
    reel: dict[str, list[tuple[Nombre, Nombre]]]   # [jour, valeur]
    reperes: dict[str, Repere] = {}                # seuils propres au bassin (morts, MES)


# --------------------------------------------------------------------------- ferme et journal
class JourneeBassin(_Ferme):
    bassin: str
    nom: str
    journee: Journee


class JourneeFerme(_Ferme):
    """Journée du jour de tous les bassins de la ferme (``GET /api/journee``)."""
    date: str
    bassins: list[JourneeBassin]


class EntreeRefusee(_Ferme):
    uuid: str
    motif: str


class EntreeRecue(_Ferme):
    """Entrée du journal reçue d'un téléphone (``journal_mobile.entrees``)."""
    uuid: str
    type: str
    bassin: str
    jour: int
    corps: dict[str, Any]
    par: str
    recu_le: str


class ReponseJournal(_Ferme):
    """Réponse à un lot du journal (``journal_mobile.recevoir``)."""
    acceptees: list[str]
    doublons: int
    refusees: list[EntreeRefusee]


# --------------------------------------------------------------------------- recherche (étape 12)
class VariableRecherche(_Ferme):
    variable: str
    libelle: str
    unite: str
    groupe: str
    origine: str
    mini: Optional[Nombre] = None
    maxi: Optional[Nombre] = None
    seuil_bas: Optional[Nombre] = None
    seuil_haut: Optional[Nombre] = None
    source_seuil: Optional[str] = None


class JourRecherche(_Ferme):
    j: int
    date: str
    mesures: dict[str, Nombre]
    taches: Optional[dict[str, int]] = None


class PlanRecherche(_Ferme):
    version: int
    duree_j: int
    statut: StatutPlan


class BassinRecherche(_Ferme):
    alias: str
    fiche: dict[str, Union[Nombre, str]]
    plan: Optional[PlanRecherche]
    jours: list[JourRecherche]


class FermeRecherche(_Ferme):
    alias: str
    bassins: list[BassinRecherche]


class DonneesRecherche(_Ferme):
    projet: str
    genere_le: str
    fermes: list[FermeRecherche]


# --------------------------------------------------------------------------- recherche (étape 13)
class ReglagesSimulation(_Ferme):
    duration: Optional[Nombre] = None
    t_c: Optional[Nombre] = None
    densite: Optional[Nombre] = None


class Scenario(_Ferme):
    id: str
    nom: str
    role: str
    quoi: str
    pourquoi: str
    regarder: str
    reglages: ReglagesSimulation


class Reglage(_Ferme):
    cle: str
    libelle: str
    unite: str
    mini: Nombre
    maxi: Nombre
    pas: Nombre


class LibelleIndicateur(_Ferme):
    cle: str
    libelle: str
    unite: str
    chiffres: int
    sens: int


class LibelleSerie(_Ferme):
    cle: str
    libelle: str
    unite: str


class CatalogueSimulations(_Ferme):
    scenarios: list[Scenario]
    reglages: list[Reglage]
    indicateurs: list[LibelleIndicateur]
    series: list[LibelleSerie]


StatutCalcul = Literal["en_attente", "en_cours", "termine", "echec", "annule"]


class ResumeSimulation(_Ferme):
    id: int
    titre: str
    statut: StatutCalcul
    progression: Nombre
    message: str
    cree_le: str
    fin: Optional[str] = None


class Tracabilite(_Ferme):
    empreinte_modele: str
    version_code: str
    scenario: str
    reglages: ReglagesSimulation
    duree_j: Nombre
    calcule_le: str


class ResultatSimulation(_Ferme):
    indicateurs: dict[str, Optional[Nombre]]
    monnaie: str
    series: dict[str, list[list[Nombre]]]
    duree_calcul_s: Optional[Nombre] = None


class Simulation(ResumeSimulation):
    scenario: str
    reglages: ReglagesSimulation
    tracabilite: Tracabilite
    resultat: Optional[ResultatSimulation]


class DemandeSimulation(_Ferme):
    scenario: str
    reglages: ReglagesSimulation = ReglagesSimulation()


class LigneComparaison(_Ferme):
    cle: str
    libelle: str
    unite: str
    chiffres: int
    sens: int
    a: Optional[Nombre]
    b: Optional[Nombre]
    ecart_pct: Optional[Nombre]
    meilleur: Optional[Literal["a", "b"]]


class ComparaisonSimulations(_Ferme):
    a: int
    b: int
    titre_a: str
    titre_b: str
    monnaie: str
    lignes: list[LigneComparaison]


class GroupeEssai(_Ferme):
    n: int
    moyenne: Optional[Nombre]
    ecart_type: Optional[Nombre]


class AnalyseEssai(_Ferme):
    variable: str
    j_debut: int
    j_fin: int
    bassins: dict[str, Optional[Nombre]]
    temoin: GroupeEssai
    traite: GroupeEssai
    difference: Optional[Nombre]
    difference_pct: Optional[Nombre]
    ic95: Optional[list[Nombre]]
    p: Optional[Nombre]
    ddl: Optional[Nombre]


class PosteCout(_Ferme):
    poste: str
    montant: Nombre


class SystemeStrategie(_Ferme):
    systeme: str
    nom: str
    total: Nombre
    invest_kg_an: Nombre
    postes: list[PosteCout]
    fcr: Optional[Nombre]
    survie: Optional[Nombre]
    kg_m3_cycle: Optional[Nombre]


class ReferenceStrategie(_Ferme):
    volume_m3: Nombre
    duree_j: Nombre
    poids_initial_g: Nombre


class Strategie(_Ferme):
    monnaie: str
    mis_a_jour: str
    reference: ReferenceStrategie
    systemes: list[SystemeStrategie]


class Reference(_Ferme):
    id: str
    section: str
    sous_section: str
    titre: str
    precision: str
    apports: list[str]
    lien: Optional[str]
    a_verifier: bool
