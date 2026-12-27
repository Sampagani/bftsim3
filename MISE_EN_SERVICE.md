# Mise en service de BFTSim

Ce guide installe le tableau de bord sur un serveur et le met à la disposition d'une équipe : connexion par compte Google ou Microsoft, rôles, sauvegardes, mises à jour.

## 1. Ce qui doit survivre

Deux choses seulement, à sauvegarder :

| Quoi | Où (Docker) | Variable | Contenu |
|---|---|---|---|
| Base SQLite | volume `bftsim-data`, `/data/bftsim.db` | `BFTSIM_DB` | comptes, journal, mesures de terrain, bassins, calculs, fiches de calage |
| Scénarios enregistrés | même volume, `/data/scenarios/` | `BFTSIM_SCENARIOS` | fichiers YAML de la page Simulation |

Le code, l'image Docker et les secrets se reconstruisent ; ces deux-là non.

## 2. Choisir où l'installer

| Option | Pour qui | Avantages | Limites |
|---|---|---|---|
| **Poste personnel** (mode local) | une personne, essais | rien à configurer | aucune connexion : tout utilisateur est administrateur ; à ne pas exposer sur un réseau |
| **Petit serveur loué (VPS)**, 2 vCPU, 4 Go | une équipe de 2 à 20 personnes | HTTPS, connexion par compte, sauvegardes programmées ; quelques euros par mois | il faut un nom de domaine et quelqu'un pour les mises à jour |
| **Serveur de l'institut ou de l'université** | équipe de recherche | données chez vous ; souvent déjà un service informatique | dépend de leurs règles (ports, proxy, Docker autorisé ou non) |
| Hébergement Streamlit gratuit | — | — | **déconseillé** : disque effacé à chaque redémarrage, donc comptes, mesures et fiches perdus |

Une installation = une base = une organisation. Dans le tableau de bord, tous les comptes voient tous les bassins ; dans l'app mobile, chaque éleveur ne voit que ceux de sa ferme. Si deux fermes ne doivent pas voir les données l'une de l'autre, faites deux installations (deux dossiers, deux domaines ou deux ports).

Capacité : une simulation de 180 jours occupe un cœur quelques secondes ; un calage ou une étude de sensibilité, plusieurs minutes. `BFTSIM_PARALLELES` règle le nombre de calculs longs menés en même temps (1 par défaut ; au plus le nombre de cœurs moins un).

## 3. Installer avec Docker (recommandé)

Sur le serveur (Linux avec Docker et le plugin compose) :

```bash
git clone https://github.com/Sampagani/bftsim3.git /opt/bftsim3
```

```bash
cd /opt/bftsim3 && cp .env.exemple .env && mkdir -p sauvegardes && chown 1000:1000 sauvegardes
```

Éditez `.env` : votre adresse dans `BFTSIM_ADMINS`, votre domaine dans `BFTSIM_DOMAINE`, le sous-domaine de l'app mobile dans `BFTSIM_DOMAINE_MOBILE` (les deux doivent pointer vers le serveur).

Configurez ensuite la connexion (section 4), puis lancez :

```bash
BFTSIM_VERSION=$(git rev-parse --short HEAD) docker compose --profile https up -d --build
```

Deux services démarrent : `bftsim` (tableau de bord, et le travailleur de calculs) et `api` (app mobile des éleveurs et son API). Ils partagent la même base.

Le profil `https` démarre Caddy, qui obtient seul un certificat Let's Encrypt pour `BFTSIM_DOMAINE`. Il faut que le domaine pointe vers le serveur et que les ports 80 et 443 soient ouverts. Sans ce profil, l'application n'écoute que sur `127.0.0.1:8501` (à placer derrière votre propre proxy).

Vérifier :

```bash
docker compose ps
```

L'état doit être `healthy` (l'image interroge `/_stcore/health` toutes les 30 s).

**Garde-fou.** L'image démarre avec `BFTSIM_EXIGER_CONNEXION=1` : tant que la connexion n'est pas configurée, la page affiche « Connexion non configurée » et ne donne accès à rien. Ne mettez `0` que pour un essai sur une machine isolée.

## 4. Connexion Google ou Microsoft

La connexion passe par `st.login` (OpenID Connect). Il faut créer une « application » chez le fournisseur.

**Google** : console Google Cloud → API et services → Identifiants → Créer un ID client OAuth → Application Web.
**Microsoft** : portail Azure → Microsoft Entra ID → Inscriptions d'applications → Nouvelle inscription, puis Certificats et secrets.

Dans les deux cas, l'adresse de redirection autorisée est :

```
https://VOTRE-DOMAINE/oauth2callback
```

Copiez ensuite `.streamlit/secrets.toml.exemple` en `.streamlit/secrets.toml` et remplissez-le :

- `redirect_uri` : l'adresse ci-dessus ;
- `cookie_secret` : une longue chaîne aléatoire, par exemple la sortie de la commande plus bas ;
- `client_id`, `client_secret` : donnés par le fournisseur ;
- `server_metadata_url` : celle de Google, ou celle de Microsoft avec votre identifiant de locataire.

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Dans `docker-compose.yml`, décommentez la ligne qui monte `./.streamlit/secrets.toml`, puis relancez :

```bash
docker compose --profile https up -d
```

Ce fichier contient des secrets : il est exclu du dépôt (`.gitignore`) et de l'image (`.dockerignore`). Gardez-en une copie dans un gestionnaire de mots de passe, pas dans les sauvegardes de l'application.

## 5. Premier administrateur et comptes

1. L'adresse mise dans `BFTSIM_ADMINS` est toujours administrateur. Connectez-vous avec elle.
2. Page **Administration → Comptes et rôles** : ajoutez chaque personne avec son adresse et son rôle (Opérateur, Chercheur, Administrateur). Une adresse absente de la liste est refusée, même si elle se connecte chez Google ou Microsoft.
3. Une fois au moins un autre administrateur enregistré dans la page, vous pouvez vider `BFTSIM_ADMINS` si vous le souhaitez.
4. Page **Journal d'activité** : connexions, simulations, changements de comptes, sauvegardes.

## 6. Sauvegardes

Une sauvegarde est une archive zip : copie cohérente de la base (prise sans arrêter l'application) et scénarios.

- **À la main** : page **Administration → Maintenance → Préparer une sauvegarde**, puis Télécharger.
- **Chaque nuit** : copiez `deploy/bftsim-sauvegarde.cron` dans `/etc/cron.d/` (adaptez le chemin). Le fichier garde 14 archives dans `/opt/bftsim3/sauvegardes`.
- **Sur un PC Windows** : dans le dossier du projet, lancez une fois `deploy\windows-sauvegarde.bat installer`. La sauvegarde se fait tout de suite, puis chaque jour à 20 h si le PC est allumé et la session ouverte (14 archives gardées dans `sauvegardes`). Pour un autre disque : `deploy\windows-sauvegarde.bat installer D:\bftsim`, et réglez `BFTSIM_SAUVEGARDES` sur ce dossier pour que la page Maintenance le surveille. Pour arrêter : `deploy\windows-sauvegarde.bat desinstaller`.
- **Hors de la machine** : une sauvegarde restée sur le serveur disparaît avec lui. Copiez le dossier `sauvegardes` ailleurs (rsync, rclone vers un stockage objet, disque de l'institut).
- **Surveiller** : la page **Administration → Maintenance** affiche la date de la dernière sauvegarde de nuit, et une alerte rouge si elle a plus de 36 h (tâche de nuit en panne).
- **Tester une restauration** une fois par trimestre, sur une autre machine ou une copie (section 8). Une sauvegarde jamais restaurée n'est pas une sauvegarde.
- Les archives sont lisibles par leur propriétaire seulement (droits 640) : elles contiennent les adresses des comptes et toutes les mesures.

Commandes utiles :

```bash
docker compose exec bftsim python -m bftsim3.admin etat
```

```bash
docker compose exec -u root bftsim python -m bftsim3.admin sauvegarder /sauvegardes --garder 14
```

```bash
docker compose exec bftsim python -m bftsim3.admin verifier
```

## 7. Mettre à jour

1. Faites une sauvegarde (section 6).
2. Vérifiez sur la page **Calculs** qu'aucun calcul n'est en cours : un redémarrage interrompt les calculs en cours, qui passent en « Échec » et sont à relancer.
3. Récupérez le code et reconstruisez :

```bash
cd /opt/bftsim3 && git pull
```

```bash
BFTSIM_VERSION=$(git rev-parse --short HEAD) docker compose --profile https up -d --build
```

4. Page **Maintenance** : la version du code doit avoir changé. Si l'**empreinte du modèle** a changé, le moteur de calcul a changé : les fiches de calage validées restent utilisables, mais la page Calage → Fiches demande une nouvelle validation avant d'en marquer d'autres « validées ». Revalidez les fiches que vous utilisez.

Revenir en arrière : `git checkout <ancien commit>` puis la même commande de reconstruction ; restaurez la sauvegarde si la base a changé entre-temps.

## 8. Restaurer

Application **et API** arrêtées (l'API fait tourner les calculs, qui écrivent dans la base) :

```bash
docker compose stop bftsim api
```

```bash
docker compose run --rm -u root bftsim sh -c "python -m bftsim3.admin restaurer /sauvegardes/bftsim-AAAAMMJJ-HHMMSS.zip --oui && chown -R bftsim:bftsim /data"
```

```bash
docker compose start bftsim api
```

`-u root` : les archives ne sont lisibles que par root ; `chown` rend ensuite les données à l'utilisateur de l'application, sinon elle ne pourrait plus écrire dans la base. La commande vérifie l'archive (intégrité de la base, chemins) avant de toucher à quoi que ce soit, et sauvegarde d'abord l'état actuel dans `/data/avant-restauration/`.

### Exercice de restauration du 20/12/2026

Fait avec Docker Compose sur une installation d'essai : bassin, plan figé, 25 mesures, fiche de calage, comptes, scénario ; sauvegarde par la commande de la tâche de nuit ; suppression complète des données (`docker compose down -v`) ; restauration ci-dessus sur une installation vide.

- **Réussi** : toutes les tables identiques à l'octet près, plan toujours figé, contrôle d'intégrité « ok », API et tableau de bord en bonne santé, l'app mobile retrouve le bassin et ses mesures.
- **Trouvé et corrigé** : (1) la tâche de nuit échouait sans bruit (dossier `sauvegardes` appartenant à root, application sous l'utilisateur 1000) : elle tourne maintenant avec `-u root` ; (2) les archives étaient lisibles et modifiables par tous : droits 640 ; (3) la procédure n'arrêtait pas l'API : elle l'arrête maintenant ; (4) rien ne signalait une sauvegarde en panne : la page Maintenance le dit.
- **Pas dans la sauvegarde** : les fichiers posés à la main dans `/data` hors base et hors scénarios, et le fichier `.streamlit/secrets.toml` (à garder ailleurs, en lieu sûr).

## 9. Entretien courant

Page **Maintenance** (administrateurs) :

- taille de la base, nombre de lignes par table, calculs par statut, travailleur de calculs actif ou non ;
- contrôle d'intégrité ;
- suppression des calculs finis depuis plus de N jours (les fiches de calage gardent leurs valeurs) ;
- compactage de la base après une grosse suppression.

Page **Suivi des bassins** (chercheurs et administrateurs) : à regarder chaque jour. Les bassins en rouge ou en orange, ceux qui ne saisissent plus, et les réponses des éleveurs aux messages.

Journaux du serveur :

```bash
docker compose logs --tail 200 bftsim
```

### Mettre à jour les dépendances

Les versions exactes installées sont dans `requirements.lock` : une image construite dans six mois contient le même Streamlit, le même pandas, etc. Pour passer à des versions plus récentes, volontairement :

1. construire une image sans le verrou, sur une copie : `pip install -r requirements.txt` ;
2. lancer les tests et l'autotest dans cette image : `python -m pytest -q tests` puis `python bftsim3/dashboard_advanced.py --selftest` ;
3. s'ils passent, régénérer le verrou : `pip freeze --all`, sans pip, setuptools ni wheel, dans `requirements.lock` ;
4. ouvrir chaque page du tableau de bord une fois avant de mettre en service.

## 10. Sans Docker

Sur un serveur Linux avec Python 3.12 :

```bash
cd /opt/bftsim3 && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

Puis adaptez et installez `deploy/bftsim.service` (systemd) ; il lance Streamlit sur `127.0.0.1:8501`. Mettez un proxy HTTPS devant (Caddy, nginx). Les sauvegardes se font avec la même commande, sans `docker compose exec` :

```bash
cd /opt/bftsim3 && BFTSIM_DB=/var/lib/bftsim/bftsim.db BFTSIM_SCENARIOS=/var/lib/bftsim/scenarios .venv/bin/python -m bftsim3.admin sauvegarder /var/backups/bftsim --garder 14
```

## 11. Variables d'environnement

| Variable | Défaut | Rôle |
|---|---|---|
| `BFTSIM_DB` | `data/bftsim.db` (image : `/data/bftsim.db`) | fichier de la base |
| `BFTSIM_SCENARIOS` | `scenarios/` (image : `/data/scenarios`) | dossier des scénarios enregistrés |
| `BFTSIM_ADMINS` | vide | adresses toujours administrateur, séparées par des virgules |
| `BFTSIM_EXIGER_CONNEXION` | `0` (image : `1`) | `1` : refuser l'accès tant que `[auth]` n'est pas configuré |
| `BFTSIM_ROLE_LOCAL` | `admin` | rôle en mode local (sans connexion) |
| `BFTSIM_PARALLELES` | `1` | calculs longs menés en même temps |
| `BFTSIM_TRAVAILLEUR` | `1` | `0` : pas de travailleur dans le serveur web (il tourne alors à part : `python -m bftsim3.jobs travailleur`) |
| `BFTSIM_VERSION` | commit git | version affichée dans Maintenance |
| `BFTSIM_URL_MOBILE` | `http://localhost:8000` | adresse de l'app mobile, pour les liens d'invitation |
| `BFTSIM_FUSEAU` | (vide : heure du serveur) | fuseau horaire des fermes, nom IANA (ex. `Africa/Algiers`) : date du jour, jour du cycle et saisies « dans le futur ». À régler si le serveur tourne en UTC (cas de Docker). Sur un PC Windows à l'heure du pays : rien à régler |
| `BFTSIM_CORS` | (vide) | origines autorisées à appeler l'API depuis un navigateur, séparées par des virgules (ex. `http://localhost:8081` pour tester l'app Expo en version web) ; inutile pour les téléphones |
| `SUPABASE_URL` | (vide) | adresse du projet Supabase : active la connexion Google dans l'app mobile |
| `SUPABASE_PUBLISHABLE_KEY` | (vide) | clé publique du projet, pour faire vérifier les jetons Google par Supabase |
| `SUPABASE_SECRET_KEY` | (vide) | clé secrète du projet : enregistre la ferme et ses membres dans Supabase (position et photos dans l'app). **Secrète : seulement sur le serveur** |
| `BFTSIM_TRAVAILLEUR_API` | `0` | `1` : l'API démarre son propre travailleur de calculs (seulement si Streamlit n'en a pas : un seul par base) |

### API du tableau de bord web

L'API du tableau de bord web (dossier `web/`, voir son README) est sous `/api/dashboard`, dans le même service que l'app mobile ; sa documentation est à `/api/dashboard/docs`.

- **Connexion Google seulement**, par Supabase (`SUPABASE_URL` et `SUPABASE_PUBLISHABLE_KEY`). Dans Supabase, laissez Google activé et désactivez Email.
- Le compte doit être inscrit dans Administration → Comptes et rôles, avec son adresse Google.
- `BFTSIM_CORS` doit contenir l'adresse du site web.
- Elle rouvre les résultats enregistrés et en compare de 2 à 4 (`/resultats/comparaison?ids=1,2,3,4`).
- Elle lance les scénarios enregistrés. Un chercheur ou un administrateur peut en modifier les réglages : ils sont enregistrés sous un nom avant le calcul. Un opérateur lance les scénarios tels quels.
- Chacun y modifie ses prix, sa monnaie, ses aliments et ses tranches de poids (les mêmes que dans Streamlit).

## 12. Limites connues

- **Un seul serveur.** SQLite convient à une équipe (quelques dizaines de personnes, écritures rares). Plusieurs copies de l'application derrière un répartiteur de charge ne sont pas prévues.
- **Les calculs longs tournent sur la même machine** que l'interface. Un calage lourd ralentit les autres utilisateurs ; gardez `BFTSIM_PARALLELES` bas.
- **Cloisonnement entre fermes** : il existe pour l'app mobile (un code d'accès = une ferme), pas dans le tableau de bord, où chercheurs et administrateurs voient tous les bassins (section 2).
- **Codes d'accès des éleveurs** : quiconque détient le code accède aux bassins de la ferme. Transmettez-le en privé ; désactivez-le si un téléphone est perdu.
- **Le modèle n'est pas validé sur des mesures réelles** : la mise en service rend l'outil accessible, elle ne le rend pas plus juste. Voir la page Calage et les fiches de calage.
