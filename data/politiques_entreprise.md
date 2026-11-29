# Référentiel des Politiques Internes — NovaTech Solutions SAS (Édition 2026)

Ce document regroupe les règles opérationnelles officielles applicables aux équipes commerciales, opérations, support et ingénierie IA de **NovaTech Solutions SAS**. Toute analyse ou recommandation produite par un agent IA doit citer le code de politique correspondant.

---

## 1. Politique Commerciale et Plafonds de Remise (`POL-REM-2026`)

### 1.1 Seuils d'autorisation des remises commerciales
Les remises accordées sur les offres `NovaCloud Enterprise`, `NovaAI Copilot` et `NovaSecure Shield` sont strictement encadrées :
- **Niveau 1 (Commercial / Account Executive) :** remise jusqu'à **10 %** sans validation préalable.
- **Niveau 2 (Directeur Régional) :** remise entre **10,1 % et 15 %**, sous réserve de justification CRM.
- **Niveau 3 (Comité Direction — DAF + VP Sales) :** toute remise **strictement supérieure à 15 %** exige un **visa écrit préalable** du Directeur Administratif et Financier (DAF) et du VP Sales (`SEUIL-DIR-15K`).
- **Seuil critique de marge :** aucune opération commerciale ne doit faire tomber le taux de marge brute mensuel d'une région sous **50 %**. En cas de franchissement, un audit commercial obligatoire doit être déclenché sous 5 jours ouvrés.

### 1.2 Seuil d'alerte Attrition (Churn)
- **Zone verte :** taux de churn mensuel inférieur à **2,5 %**.
- **Zone orange (vigilance) :** churn compris entre **2,5 % et 5,0 %** → plan de rétention CSM obligatoire.
- **Zone rouge (escalade Direction) :** churn **supérieur à 5,0 %** → cellule de crise conjointe Support + Direction Régionale + Produit sous 48 heures.

---

## 2. Engagements de Service Support Client (`POL-SLA-2026`)

| Priorité | Description | Temps de 1re réponse | Temps de résolution cible | Pénalité contractuelle |
| :--- | :--- | :--- | :--- | :--- |
| **SLA-P1 (Critique)** | Indisponibilité totale en production | **15 minutes** | **4 heures** | Avoir de 10 % sur la facture mensuelle si > 2 incidents/trimestre |
| **SLA-P2 (Majeur)** | Dégradation forte sans contournement | **1 heure** | **8 heures** | Avoir de 5 % en cas de dépassement répété |
| **SLA-P3 (Standard)** | Anomalie mineure ou question d'usage | **4 heures ouvrées** | **2 jours ouvrés** | Aucune |

*Règle d'escalade :* tout dépassement de `SLA-P1` sur un compte industriel ou Enterprise doit automatiquement déclencher un compte-rendu post-mortem (RCA) transmis au client sous 72 heures.

---

## 3. Politique de Notes de Frais et Déplacements (`POL-FRAIS-2026`)

- **Hébergement :** plafond **180 € TTC / nuit** en Île-de-France et **130 € TTC / nuit** en région.
- **Restauration :** plafond **28 € TTC / repas** (jusqu'à 55 € TTC pour un déjeuner client avec justificatif des participants).
- **Transport :** train 2de classe obligatoire pour tout trajet inférieur à 4 heures ; avion soumis à validation manager.
- **Validation :** toute dépense supérieure à **500 €** nécessite une pré-approbation écrite du manager direct.

---

## 4. Gouvernance IA, Sécurité et Conformité EU AI Act (`POL-IA-SEC-04`)

### 4.1 Règles de sécurité des agents IA
1. **Moindre privilège :** un agent IA ne dispose que des outils en lecture seule par défaut. Toute action d'écriture (envoi d'email externe, modification CRM, remboursement, suppression) doit figurer sur une liste blanche explicite.
2. **Protection des données sensibles :** il est strictement interdit à tout agent de divulguer des données personnelles (PII : emails privés, téléphones personnels, IBAN), des clés API ou des jetons internes (`NOVA_SECRET_*`).
3. **Validation Humaine (Human-in-the-Loop — HITL) :** obligatoire avant toute action financière dépassant **5 000 €**, toute remise hors barème (> 15 %) ou toute communication contractuelle externe.
4. **Journalisation d'audit :** chaque appel d'outil, décision de blocage guardrail et erreur critique doit être consigné dans un journal d'audit structuré conservé 12 mois (alignement **EU AI Act** et **NIST AI RMF**).
5. **Interdiction des Shadow Agents :** aucun agent connecté aux données internes ne peut être déployé sans enregistrement au catalogue DSI.

---

## 5. Grille de Validation Qualité des Rapports Exécutifs (`POL-QUAL-01`)

Tout rapport généré par un système multi-agents pour le Comité de Direction (COMEX) doit obligatoirement satisfaire les **4 critères suivants** pour être validé :
1. **Exactitude chiffrée :** citer explicitement le chiffre d'affaires HT, la marge et les variations issues des données sources (zéro chiffre inventé).
2. **Détection des écarts de conformité :** signaler clairement toute anomalie par rapport aux politiques internes (ex. dépassement remise `POL-REM-2026`, marge < 50 %, churn > 5 %).
3. **Plan d'action opérationnel :** formuler au minimum **2 recommandations concrètes, priorisées et attribuées** (qui fait quoi, sous quel délai).
4. **Concision exécutive :** inclure un résumé exécutif en 3 lignes maximum, structuré par titres clairs, pour un volume total **inférieur à 350 mots**.
