# FootConnect — Pack Complet

Ce dossier contient tous les fichiers nécessaires pour tester, héberger et utiliser **FootConnect** sur PC (VS Code), sur le Web (Streamlit Cloud + Supabase / GitHub Pages) et sur téléphone.

## Contenu du dossier `FootConnect/`
- `footconnect_online.py` : Application principale en ligne (Python + Streamlit + Supabase + Chat Vestiaire).
- `footconnect.py` : Version locale Python/Streamlit autonome.
- `setup.sql` : Script SQL à exécuter dans Supabase (tables, sécurité RLS, stockage vidéos).
- `chat.sql` : Script SQL à exécuter dans Supabase pour le chat en direct.
- `requirements.txt` : Bibliothèques Python nécessaires (`streamlit`, `supabase`).
- `.streamlit/secrets.toml.example` : Modèle de configuration des clés Supabase (à renommer en `secrets.toml` sur ton PC).
- `.gitignore` : Empêche l'envoi accidentel de tes clés secrètes sur GitHub.
- `index.html` : Version web autonome prête à ouvrir dans un navigateur ou à publier sur GitHub Pages.
- `ETAPES.md` : Guide pas-à-pas pour lancer sur VS Code, mettre en ligne et installer sur mobile.
