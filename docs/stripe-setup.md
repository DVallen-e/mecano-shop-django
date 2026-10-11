# Configuration Stripe

## Variables d’environnement

Configure ces variables dans l’environnement de l’application, sans les ajouter
au dépôt :

- `STRIPE_SECRET_KEY` : clé secrète Stripe de test (`sk_test_...`) pendant le
  développement, puis clé live en production.
- `STRIPE_WEBHOOK_SECRET` : secret de signature du webhook (`whsec_...`).

Après toute modification des modèles, appliquer les migrations :

```sh
python manage.py migrate
```

## Webhook local

Installer Stripe CLI et utiliser les clés Stripe **de test** (`sk_test_...`)
dans le `.env` local. Démarrer Django dans un premier terminal :

```sh
python manage.py runserver
```

Dans un deuxième terminal, lancer l’écoute et le transfert des événements :

```sh
stripe listen \
  --events checkout.session.completed,checkout.session.async_payment_succeeded,checkout.session.async_payment_failed,checkout.session.expired,payment_intent.payment_failed,payment_intent.succeeded \
  --forward-to localhost:8000/payments/webhook/stripe/
```

Stripe CLI affiche un secret `whsec_...` au démarrage. Le copier dans le `.env`
comme `STRIPE_WEBHOOK_SECRET`, puis redémarrer Django pour qu’il le recharge.
Garder `stripe listen` actif pendant le test. Le secret CLI est distinct du
secret de l’endpoint configuré dans le Dashboard Stripe.

Effectuer ensuite une commande de test sur le site avec la carte Stripe de test
`4242 4242 4242 4242`, une date d’expiration future et un CVC quelconque.
Pendant la confirmation, le terminal Stripe doit afficher l’événement
`checkout.session.completed` et la réponse HTTP `200` de l’application, par
exemple :

```text
--> checkout.session.completed [evt_...]
<-- [200] POST http://localhost:8000/payments/webhook/stripe/ [evt_...]
```

Le terminal Django doit également montrer
`POST /payments/webhook/stripe/ ... 200`. Un `400` indique généralement un
secret de signature incorrect ou périmé; reprendre le `whsec_...` de l’écoute
Stripe CLI active et redémarrer Django. Un `503` indique que le secret webhook
n’est pas configuré. La page `/payments/return/` ne confirme pas à elle seule
le paiement: c’est la livraison réussie du webhook qui fait foi.

Les sessions de test ont un identifiant `cs_test_...`. Les événements créés
avec `stripe trigger` sont utiles pour tester la réception du webhook, mais ne
représentent pas forcément une commande de la boutique: pour vérifier toute
l’intégration, démarrer le paiement depuis une commande réelle de test sur le
site.

## Endpoint de production

Dans Stripe, déclarer l’endpoint HTTPS
`https://<domaine>/payments/webhook/stripe/` et écouter les événements :

- `checkout.session.completed`
- `checkout.session.async_payment_succeeded`
- `checkout.session.async_payment_failed`
- `checkout.session.expired`
- `payment_intent.payment_failed`
- `payment_intent.succeeded`

Le checkout crée la commande et réserve le stock avant de rediriger directement
le client vers Stripe. Le webhook, et non la redirection de retour du navigateur,
met à jour le statut de paiement et confirme une commande. Les sessions expirées
ou paiements échoués libèrent la réservation; un nouvel essai la réserve de
nouveau. Un refus carte (`payment_intent.payment_failed`) est enregistré sans
fermer la session Checkout ni libérer le stock: le client peut réessayer dans
Checkout. La confirmation de paiement provient d’un événement Stripe signé et
vérifié, jamais de la redirection du navigateur. `checkout.session.completed`
confirme une session payée; `payment_intent.succeeded` confirme aussi le paiement
après validation du montant, de la devise et des métadonnées de commande.

Les sessions dont l’identifiant commence par `cs_test_` sont en mode test et ne
correspondent pas à un paiement réel. Pour les paiements en production, utiliser
les clés live et le secret `whsec_...` de l’endpoint webhook live.

Dans l’admin des commandes, l’action « Expire Stripe sessions pending over
10 hours and release stock » récupère la session auprès de Stripe. Elle ne libère
le stock que si Stripe confirme son expiration; les sessions terminées ou les
erreurs Stripe ne libèrent pas le stock.

## Apple Pay et Google Pay

Activer les moyens de paiement correspondants dans le Dashboard Stripe.
Stripe Checkout les présente lorsque le navigateur/appareil et le compte sont
éligibles. En production, utiliser HTTPS et compléter la vérification du
domaine demandée par Stripe pour les wallets. La collecte d’adresse de livraison
est actuellement limitée à la France.
