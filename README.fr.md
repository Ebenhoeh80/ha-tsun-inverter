<p align="center">
  <img src="custom_components/tsun/brand/icon@2x.png" alt="TSUN Inverter" width="128">
</p>

<h1 align="center">TSUN Inverter pour Home Assistant</h1>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/marketplace_repository/?owner=Ebenhoeh80&repository=ha-tsun-inverter&category=integration"><img src="https://my.home-assistant.io/badges/marketplace_repository.svg" alt="Ouvrir dans le Marketplace"></a>
  <a href="https://github.com/Ebenhoeh80/ha-tsun-inverter/releases"><img src="https://img.shields.io/github/v/release/Ebenhoeh80/ha-tsun-inverter?style=for-the-badge" alt="GitHub Release"></a>
  <a href="https://github.com/Ebenhoeh80/ha-tsun-inverter/releases"><img src="https://img.shields.io/github/downloads/Ebenhoeh80/ha-tsun-inverter/total?style=for-the-badge&label=T%C3%A9l%C3%A9chargements" alt="Téléchargements des releases"></a>
</p>


[![Sponsoriser sur GitHub](https://img.shields.io/badge/%E2%9D%A4%20Sponsoriser%20sur%20GitHub-EA4AAA?style=for-the-badge&logo=githubsponsors&logoColor=white)](https://github.com/sponsors/Ebenhoeh80)
[![Faire un don via PayPal](https://img.shields.io/badge/%E2%9D%A4%20Faire%20un%20don%20via%20PayPal-00457C.svg?style=for-the-badge&logo=paypal&logoColor=white)](https://www.paypal.com/pool/9p84qTHCFr?sr=wccr)
[![Buy Me a Coffee](https://img.shields.io/badge/%E2%98%95%20Buy%20me%20a%20coffee-FFDD00.svg?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/daneben)

[English](README.md) · [Deutsch](README.de.md) · Français · [Español](README.es.md)


[![Dépôt personnalisé HACS](https://img.shields.io/badge/HACS-custom-orange.svg)](https://hacs.xyz/docs/repositories)

Intégration Home Assistant pour les onduleurs et batteries TSUN Gen3/Gen3+. Elle prend en charge le
[proxy TSUN Gen3](https://github.com/s-allius/tsun-gen3-proxy) local via MQTT ainsi que l'API TSUN Smart en lecture seule.

## Démarrage rapide

1. Installez l'intégration via Marketplace/HACS et redémarrez Home Assistant.
2. Ouvrez **Paramètres → Appareils et services → Ajouter une intégration** et choisissez **TSUN Inverter**.
3. Sélectionnez **Proxy MQTT** ou **TSUN Smart Cloud**.
4. Pour MQTT, vérifiez `tsun/#`; pour le cloud, saisissez les identifiants et sélectionnez la centrale.
5. Ouvrez l'appareil créé et vérifiez les entités PV, batterie, diagnostic ou statut.

## Portée et limites

L'intégration fournit des données MQTT locales et des données cloud en lecture seule. Elle ne garantit pas tous les modèles, firmwares ou fonctions du proxy. Les entités Number/Select sont actuellement locales et n'ont aucun effet confirmé sur l'onduleur. Aucun déverrouillage, mise à jour firmware ou écriture distante.

## Sécurité et confidentialité

- Conservez les identifiants MQTT sur un broker privé authentifié; évitez les brokers publics.
- Le mot de passe cloud est transformé en empreinte SHA-256 avant stockage.
- Aucun unlock, firmware ou écriture de configuration n'est exposé.
- Redactez comptes, jetons, numéros de série, ID de station, adresses IP privées et identifiants MQTT des rapports publics.

## Vérification et preuves

- **verified** : confirmé à plusieurs reprises ou indépendamment.
- **measured** : observation live ou matérielle datée.
- **derived** : calculé à partir de données observées.
- **hypothesis** : plausible, non confirmé.
- **unknown** : aucune preuve.

Les tests unitaires vérifient le code local. La compatibilité live cloud, HAOS, firmware et matériel reste séparée.

## Prérequis

### Source MQTT
- Home Assistant 2026.6.0 ou version ultérieure (requis pour `RepairsFlowResult` dans le flux de réparation cloud)
- L'intégration MQTT de Home Assistant doit être configurée
- Un proxy TSUN Gen3 publiant ses données sur le même broker

### Source TSUN Smart Cloud
- Un compte valide de l'application TSUN Smart
- Une centrale et un onduleur visibles dans ce compte
- Accès réseau à `pro.talent-monitoring.com`

Le mot de passe n'est pas enregistré en clair : il est transformé en empreinte SHA-256 avant le stockage dans l'entrée de configuration de Home Assistant.

## Installation via HACS

1. HACS → **Intégrations** → menu (⋮) → **Dépôts personnalisés**.
2. Ajoutez `https://github.com/Ebenhoeh80/ha-tsun-inverter` avec le type **Integration**.
3. Recherchez « TSUN Inverter », installez-le et redémarrez Home Assistant.
4. **Paramètres → Appareils et services → Ajouter une intégration** → sélectionnez « TSUN Inverter ».
5. Choisissez la source de données :
   - **Proxy MQTT** : confirmez la configuration ; l'intégration MQTT existante détecte les onduleurs automatiquement.
   - **TSUN Smart Cloud** : saisissez les identifiants de l'application, sélectionnez la centrale si nécessaire et choisissez l'intervalle de 10 à 180 secondes.

## Installation manuelle

Copiez `custom_components/tsun/` dans le répertoire `config/custom_components/` de votre installation Home Assistant, puis redémarrez HA.

## Entités fournies

| Plateforme | Entité |
|---|---|
| Sensor | Puissance nominale, production journalière, production totale |
| Sensor (cloud) | Puissance PV, production PV jour/mois/an/total, MPPT 1/2 puissance/tension/courant/production, température, batterie SOC/puissance, énergie restante, consommation maison, puissance réseau |
| Sensor (diagnostic) | Erreurs logicielles, commandes AT bloquées, compteurs MQTT |
| Binary sensor | Statut en ligne |
| Update | Version connue de l'intégration |

Les nouveaux nœuds sont détectés automatiquement dès que le proxy publie des données. Au maximum 16 nœuds sont pris en compte ; le nœud configuré est prioritaire.


## Remarque sur les entités en double

Le proxy peut publier lui-même des messages de découverte MQTT. Si les deux mécanismes sont actifs, des entités en double sont créées. Soit désactivez la découverte dans le proxy (réglez `ha.discovery_prefix` sur une valeur inutilisée), soit ignorez les entités MQTT créées automatiquement dans Home Assistant.

## Cas d'utilisation

- Afficher les valeurs PV, batterie, compteur et MPPT dans le tableau de bord Énergie ou une vue personnalisée.
- Alerter lorsqu'un onduleur devient indisponible ou qu'une erreur logicielle est signalée.
- Comparer la production journalière et totale, l'état de la batterie et la consommation domestique.

## Exemple d'automatisation

```yaml
automation:
  - alias: "Alerter si l'onduleur TSUN est hors ligne"
    triggers:
      - trigger: state
        entity_id: binary_sensor.tsun_inv_1_online
        to: "off"
        for:
          minutes: 10
    actions:
      - action: persistent_notification.create
        data:
          title: "Onduleur TSUN hors ligne"
          message: "L'onduleur TSUN n'est pas disponible depuis 10 minutes."
```

L'identifiant d'entité est un exemple; utilisez celui affiché dans **Paramètres → Appareils et services**.

## Dépannage

- **Aucune entité :** vérifiez les topics MQTT `tsun/#` ou l'identification cloud, la station et l'accès au compte.
- **Connexion cloud refusée :** utilisez le flux de réauthentification.
- **Valeurs obsolètes :** attendez l'intervalle cloud ou vérifiez le proxy MQTT et le broker.
- **Entités en double :** désactivez la découverte MQTT du proxy.
- **Entités supprimées après la mise à jour :** les entités supprimées de taux AT et de mode d'accès peuvent rester comme entrées orphelines dans le registre des entités ; supprimez-les manuellement dans **Paramètres → Appareils et services → Entités**.


## Désinstallation

Supprimez l'intégration dans **Paramètres → Appareils et services**, puis retirez son config entry. Aucun compte cloud, broker ou appareil n'est supprimé automatiquement.

## Documentation

- [Index de documentation](docs/README.md)
- [Contrat API cloud](docs/API.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Sécurité](SECURITY.md)
- [Contribuer](CONTRIBUTING.md)
- [Support](SUPPORT.md)
- [Journal des changements](CHANGELOG.md)

## Développement

Les contrôles locaux et la CI GitHub utilisent les mêmes outils épinglés (Ruff 0.17.6, MyPy 2.4.1, pytest 9.0.3, Home Assistant 2026.11.2). Home Assistant 2026.11 exige Python ≥ 3.14.2. Le `pyproject.toml` racine contient les règles Ruff, les options de formatage et `asyncio_mode = "auto"` pour `pytest-homeassistant`.

```bash
python -m pip install \
  coverage==7.17.4 \
  pytest==9.0.3 \
  pytest-asyncio==1.4.0 \
  ruff==0.17.6 \
  mypy==2.4.1 \
  homeassistant==2026.11.2 \
  pytest-homeassistant==2026.11.2 \
  probatio==0.13.0 \
  voluptuous==0.16.0
```

```bash
ruff check custom_components/tsun
ruff format --check custom_components/tsun
mypy custom_components/tsun --ignore-missing-imports --explicit-package-bases
coverage run --source=custom_components/tsun --omit=*/tests/* \
  -m pytest custom_components/tsun/tests -q --tb=short
coverage report -m
```

Les tests importent de vraies classes Home Assistant et s'exécutent avec `pytest-homeassistant` (2026.11.2). Il n'existe volontairement aucun module factice global dans `sys.modules` ; les objets HA sont remplacés par `unittest.mock` si nécessaire. `--source` est indiqué sous forme de chemin de fichier : en tant que nom de paquet, coverage importerait `custom_components.tsun` avant le début de la mesure et signalerait à tort 0 %.

## ❤️ Soutenir ce projet

<div align="center">

**Je développe et maintiens ce projet pendant mon temps libre et je couvre moi-même les frais courants – mon temps, l'électricité, les outils et l'équipement informatique.**

Le sponsoring est facultatif et n'ouvre droit ni à un support, ni à des fonctionnalités, ni à des délais de réponse. Chaque contribution, même modeste, aide. Merci ! 🙏

<a href="https://github.com/sponsors/Ebenhoeh80">
  <img src="https://img.shields.io/badge/%E2%9D%A4%20Sponsoriser%20sur%20GitHub-EA4AAA?style=for-the-badge&logo=githubsponsors&logoColor=white" alt="Sponsoriser sur GitHub" height="42">
</a>
<a href="https://www.paypal.com/pool/9p84qTHCFr?sr=wccr">
  <img src="https://img.shields.io/badge/%E2%9D%A4%20Faire%20un%20don%20via%20PayPal-PayPal-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="Faire un don via PayPal" height="42">
</a>
<a href="https://buymeacoffee.com/daneben">
  <img src="https://img.shields.io/badge/%E2%98%95%20Buy%20me%20a%20coffee-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black" alt="Buy Me a Coffee" height="42">
</a>

</div>

## Support

Consultez [SUPPORT.md](SUPPORT.md). Signalez toute vulnérabilité de manière privée via [SECURITY.md](SECURITY.md).

## Licence

MIT. Le proxy TSUN Gen3 lui-même reste sous sa licence d'origine.
