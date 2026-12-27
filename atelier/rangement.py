"""Range des octets dans un petit fichier texte : une liste JSON d'un seul morceau en base64."""
import base64, json

def ranger(chemin, octets):
    json.dump([base64.b64encode(octets).decode()], open(chemin, 'w'))
