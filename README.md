# G13-Webapp - Contrôle Moteur DC via PWM

Nous avons choisi de réaliser une application complète de contrôle/commande d'un moteur CC via PWM en utilisant une **communication série entre un microcontrôleur Arduino et un serveur web Flask en Python**. L'utilisateur peut ainsi contrôler le moteur à travers une **interface web**, accessible en étant connecté au même réseau local que la machine hôte.

> La solution n'est pas un système d'**asservissement P.I.** (Proportionnel-Intégré) complet, comme prévu pour la prochaine phase du projet et mentionné lors des interventions en classe, mais plutôt une application de contrôle basique.