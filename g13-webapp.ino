/*
 * G13-Webapp - Contrôle Moteur DC via PWM
 * 
 * Ce programme permet de contrôler un moteur à courant continu via un hacheur PWM.
 * Communication série avec une webapp Flask.
 * 
 * Alimentation externe: 12V pour le moteur via le hacheur
 */

//  ██████╗  ██╗██████╗ 
// ██╔════╝ ███║╚════██╗
// ██║  ███╗╚██║ █████╔╝
// ██║   ██║ ██║ ╚═══██╗
// ╚██████╔╝ ██║██████╔╝
//  ╚═════╝  ╚═╝╚═════╝ 
                     

// Définition des pins
const int PIN_PWM = 9;      // Pin PWM pour contrôler la vitesse
const int PIN_DIR = 8;      // Pin de direction pour le shield MD10 R2

// Variables globales
int vitesse = 0;            // Vitesse du moteur (0-255)
int direction = 1;          // Direction: 1 = avant, 0 = arrière
bool moteurActif = false;   // État du moteur

void setup() {
  // Initialisation de la communication série
  Serial.begin(9600);
  
  // Configuration des pins en sortie
  pinMode(PIN_PWM, OUTPUT);
  pinMode(PIN_DIR, OUTPUT);
  
  // Arrêt initial du moteur
  arreterMoteur();
  
  Serial.println("G13-Webapp - Contrôleur Moteur DC initialisé");
  Serial.println("Commandes disponibles:");
  Serial.println("  V<0-255>  : Définir la vitesse (ex: V128)");
  Serial.println("  D<0-1>    : Définir la direction (0=arrière, 1=avant)");
  Serial.println("  START     : Démarrer le moteur");
  Serial.println("  STOP      : Arrêter le moteur");
  Serial.println("  STATUS    : Afficher l'état actuel");
}

void loop() {
  // Vérifier si des données sont disponibles sur le port série
  if (Serial.available() > 0) {
    String commande = Serial.readStringUntil('\n');
    commande.trim();  // Supprimer les espaces et retours à la ligne
    
    traiterCommande(commande);
  }
}

void traiterCommande(String commande) {
  commande.toUpperCase();  // Convertir en majuscules pour simplifier
  
  if (commande.startsWith("V")) {
    // Commande de vitesse: V<valeur>
    int nouvelleVitesse = commande.substring(1).toInt();
    
    if (nouvelleVitesse >= 0 && nouvelleVitesse <= 255) {
      vitesse = nouvelleVitesse;
      
      if (moteurActif) {
        appliquerVitesse();
      }
      
      Serial.print("OK:VITESSE:");
      Serial.println(vitesse);
    } else {
      Serial.println("ERREUR:VITESSE_INVALIDE");
    }
  }
  else if (commande.startsWith("D")) {
    // Commande de direction: D<0 ou 1>
    int nouvelleDirection = commande.substring(1).toInt();
    
    if (nouvelleDirection == 0 || nouvelleDirection == 1) {
      direction = nouvelleDirection;
      
      if (moteurActif) {
        appliquerDirection();
        appliquerVitesse();
      }
      
      Serial.print("OK:DIRECTION:");
      Serial.println(direction == 1 ? "AVANT" : "ARRIERE");
    } else {
      Serial.println("ERREUR:DIRECTION_INVALIDE");
    }
  }
  else if (commande == "START") {
    // Démarrer le moteur
    demarrerMoteur();
    Serial.println("OK:MOTEUR:DEMARRE");
  }
  else if (commande == "STOP") {
    // Arrêter le moteur
    arreterMoteur();
    Serial.println("OK:MOTEUR:ARRETE");
  }
  else if (commande == "STATUS") {
    // Envoyer l'état actuel
    envoyerStatus();
  }
  else {
    Serial.println("ERREUR:COMMANDE_INCONNUE");
  }
}

void demarrerMoteur() {
  moteurActif = true;
  appliquerDirection();
  appliquerVitesse();
}

void arreterMoteur() {
  moteurActif = false;
  analogWrite(PIN_PWM, 0);
  digitalWrite(PIN_DIR, LOW);
}

void appliquerVitesse() {
  if (moteurActif) {
    analogWrite(PIN_PWM, vitesse);
  }
}

void appliquerDirection() {
  if (direction == 1) {
    // Rotation avant
    digitalWrite(PIN_DIR, HIGH);
  } else {
    // Rotation arrière
    digitalWrite(PIN_DIR, LOW);
  }
}

void envoyerStatus() {
  Serial.print("STATUS:");
  Serial.print("VITESSE=");
  Serial.print(vitesse);
  Serial.print(",DIRECTION=");
  Serial.print(direction == 1 ? "AVANT" : "ARRIERE");
  Serial.print(",MOTEUR=");
  Serial.println(moteurActif ? "ACTIF" : "ARRETE");
}