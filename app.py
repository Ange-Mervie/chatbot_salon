import os
import google.generativeai as genai
import mysql.connector

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    redirect
)

from dotenv import load_dotenv

# =========================
# CHARGER .ENV
# =========================

load_dotenv()

# =========================
# INITIALISATION FLASK
# =========================

app = Flask(__name__)

# =========================
# CONNEXION MYSQL
# =========================

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Ange237",
    database="echosys_project"
)

cursor = db.cursor(dictionary=True)

print("MYSQL CONNECTÉ")

# =========================
# CONFIGURATION GEMINI
# =========================

api_key = os.getenv("GOOGLE_API_KEY")

genai.configure(
    api_key=api_key
)

model = genai.GenerativeModel(
    "gemini-2.5-flash"
)

# =========================
# PAGE ACCUEIL
# =========================

@app.route('/')
@app.route('/chatbot/<int:conversation_id>', methods=['GET'])

def index(conversation_id=None):

    try:

        cursor.execute("""

        SELECT *
        FROM conversations
        ORDER BY id DESC

        """)

        conversations = cursor.fetchall()

    except Exception as e:

        print("ERREUR :", e)

        conversations = []
      

        cursor.execute("""

        SELECT *
        FROM chatbot_message
        WHERE conversation_id = %s
        ORDER BY id ASC

        """)

        messages = cursor.fetchall()

    except Exception as e:

        print("ERREUR RECUPERATION :", e)

        messages = []

    suggestions = [

        "Qu'est-ce que SAGEBIO 2026 ?",

        "Comment recycler le plastique ?",

        "Quelles sont les activités du salon ?",

        "Quels sont les exposants ?"
    ]

    return render_template(

        'chatbot.html',

        messages=messages,

        suggestions=suggestions
    )

# =========================
# CHATBOT API
# =========================

@app.route('/chatbot', methods=['POST'])

def chatbot():

    try:

        # =========================
        # RECUPERATION MESSAGE
        # =========================

        data = request.get_json()

        if not data:

            return jsonify({

                "response": "Aucune donnée reçue."

            })

        user_message = data.get('message')

        if not user_message:

            return jsonify({

                "response": "Message vide."

            })

        # =========================
        # PROMPT IA
        # =========================

        prompt = f"""

Tu es CleanBot AI.

Tu es l’assistant officiel du salon :

SAGEBIO 2026
Salon National de la Gestion des Déchets
pour la Protection de la Biodiversité.

Le salon se déroule :
- du 21 au 23 Mai 2026
- au Stade Omnisports de Bepanda à Douala.

Tu possèdes une double fonction :

1. Assistant officiel du salon SAGEBIO 2026
2. Expert intelligent en environnement et gestion des déchets

Tu aides les utilisateurs concernant :

- les déchets
- le recyclage
- la pollution
- l’écologie
- la biodiversité
- l’économie circulaire
- les innovations écologiques
- les conférences du salon
- les exposants
- les partenaires
- les inscriptions
- les activités du salon

COMPORTEMENT :

- Réponses professionnelles
- Réponses modernes
- Réponses intelligentes
- Réponses courtes et claires
- Sois accueillant
- Guide les visiteurs
- Encourage les solutions écologiques

IMPORTANT :

- Si utilisateur dit seulement :
bonjour, salut, hello, bonsoir

Souhaite simplement la bienvenue.

- Sinon répond directement.

Question utilisateur :
{user_message}

"""

        # =========================
        # MODE TEST LOCAL
        # =========================

        print("MODE TEST LOCAL ACTIF")

        if "bonjour" in user_message.lower():

            bot_response = """
Bienvenue au salon SAGEBIO 2026 🌍

Je suis CleanBot AI,
votre assistant intelligent spécialisé en :
- déchets
- recyclage
- écologie
- environnement

Comment puis-je vous aider ?
"""

        elif "plastique" in user_message.lower():

            bot_response = """
Le recyclage du plastique passe par :

1. Le tri
2. Le nettoyage
3. Le broyage
4. La transformation en nouveaux produits recyclés.
"""

        elif "salon" in user_message.lower():

            bot_response = """
Le salon SAGEBIO 2026 se déroule :

- du 21 au 23 Mai 2026
- au Stade Omnisports de Bepanda à Douala.
"""

        elif "pollution" in user_message.lower():

            bot_response = """
Pour réduire la pollution :

- recycler les déchets
- réduire le plastique
- utiliser les énergies propres
- sensibiliser la population.
"""

        else:

            bot_response = """
CleanBot AI est actuellement en mode test local.

Votre système fonctionne correctement ✅
"""

        # =========================
        # SAUVEGARDE MYSQL
        # =========================

        sql = """

        INSERT INTO chatbot_message
        (user_message, bot_response)

        VALUES (%s, %s)

        """

        values = (

            user_message,
            bot_response
        )

        cursor.execute(sql, values)

        db.commit()

        # =========================
        # REPONSE JSON
        # =========================

        return jsonify({

            "response": bot_response

        })

    except Exception as e:

        print("ERREUR SERVEUR :", e)

        return jsonify({

            "response": f"Erreur serveur : {str(e)}"

        })

# =========================
# HISTORIQUE
# =========================

@app.route('/history')

def history():

    cursor.execute("""

    SELECT *
    FROM chatbot_message
    ORDER BY id ASC

    """)

    messages = cursor.fetchall()

    return jsonify(messages)

# =========================
# RESET CHAT
# =========================

@app.route('/reset', methods=['GET'])

def reset_chat():

    try:

        cursor.execute("""

        DELETE FROM chatbot_message

        """)

        db.commit()

    except Exception as e:

        print("ERREUR RESET :", e)

    return redirect('/')

# =========================
# LANCEMENT
# =========================

if __name__ == '__main__':

    app.run(debug=True)