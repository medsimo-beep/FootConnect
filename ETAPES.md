# FootConnect : toutes les étapes pour avoir l'application en ligne

## Partie A : tester sur ton ordinateur (VS Code)
1. Installe Python (python.org). Coche "Add Python to PATH" pendant l'installation. Installe aussi VS Code.
2. Dézippe `footconnect_online.zip` dans un dossier `FootConnect`, puis VS Code > File > Open Folder.
3. Terminal de VS Code : `pip install -r requirements.txt`
4. Crée un compte gratuit sur supabase.com, puis New project (nom : FootConnect). Note le mot de passe de la base.
5. Supabase > SQL Editor > New query : colle tout `setup.sql`, clique Run. Puis nouvelle requête avec tout `chat.sql`, Run.
6. Supabase > Project Settings > API : copie "Project URL" et la clé "anon public".
7. Dans VS Code, copie `.streamlit/secrets.toml.example` en `.streamlit/secrets.toml` et remplace les deux valeurs.
8. Pour les tests : Supabase > Authentication > Providers > Email : désactive "Confirm email".
9. Terminal : `streamlit run footconnect_online.py`
10. Teste : crée un compte, publie un clip avec vidéo, actualise la page (tu restes connecté), écris dans le Chat.

## Partie B : mettre l'application en ligne (lien pour tout le monde)
11. Crée un compte sur github.com, puis New repository, nom : FootConnect.
12. Envoie tous les fichiers du dossier dans ce dépôt (bouton "uploading an existing file"), SAUF `.streamlit/secrets.toml`.
    Le fichier `.gitignore` est déjà prêt pour ça.
13. Va sur share.streamlit.io, connecte-toi avec GitHub, clique "Create app" / "New app".
14. Choisis le dépôt FootConnect, branche main, fichier principal : `footconnect_online.py`.
15. Dans "Advanced settings" > Secrets, colle :
        SUPABASE_URL = "https://TON-PROJET.supabase.co"
        SUPABASE_KEY = "TA-CLE-ANON-PUBLIC"
16. Choisis l'adresse (par exemple footconnect), clique Deploy. Après quelques minutes, l'application est en ligne.
17. Supabase > Authentication > URL Configuration : mets l'adresse de ton application dans "Site URL".
18. Avant le vrai lancement : réactive "Confirm email" (étape 8) pour éviter les faux comptes.

## Partie C : l'avoir comme application sur le téléphone
- Android (Chrome) : ouvre le lien > menu ⋮ > "Ajouter à l'écran d'accueil" ou "Installer l'application".
- iPhone (Safari) : bouton Partager > "Sur l'écran d'accueil".
L'icône s'appelle FootConnect et ouvre l'application en plein écran.

## À savoir
- Les applications gratuites Streamlit s'endorment après un moment sans visite : un bouton permet de les réveiller.
- Les projets Supabase gratuits ont des limites (stockage des vidéos, pause après une semaine sans activité). À vérifier sur leur site.
- Une application dans le Play Store ou l'App Store demande une autre technologie (Flutter ou React Native) : c'est une réécriture.
