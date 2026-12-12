# Intro to Generative Models - Taxonomie des modèles génératifs


## L'idée de base

Un modèle génératif apprend la distribution des données p(x) pour pouvoir produire de nouveaux exemples qui leur ressemblent. On dispose d'échantillons x₁, …, xₙ tirés d'une distribution inconnue p\_data, et on cherche un modèle p\_θ aussi proche que possible.

L'objectif le plus classique est le maximum de vraisemblance, qui revient à minimiser la divergence KL entre p\_data et p\_θ :

```latex
\theta^* = \arg\max_\theta \; \mathbb{E}_{x \sim p_{data}} \left[ \log p_\theta(x) \right] \iff \arg\min_\theta \; \mathrm{KL}(p_{data} \,\|\, p_\theta)
```

Un modèle génératif doit idéalement savoir faire trois choses :

- **Échantillonner** : générer un nouveau x \~ p\_θ.
- **Évaluer** : calculer p\_θ(x) pour un x donné (utile pour la détection d'anomalies, la compression, la comparaison de modèles).
- **Représenter** : apprendre un espace latent z qui résume les données.

Aucune famille ne fait les trois parfaitement. Toute la taxonomie découle de ce compromis : chaque famille sacrifie quelque chose pour rendre l'apprentissage possible.

## Le grand découpage

Toute la taxonomie repose sur une question : le modèle définit-il explicitement p\_θ(x) ? Si oui (densité explicite), on l'entraîne par maximum de vraisemblance, exactement ou via une approximation. Si non (densité implicite), on apprend seulement un procédé pour générer des échantillons.

&#91;embedded content: taxonomie des modèles génératifs · 2 branches, 6 familles\]

Plus on descend dans l'arbre, plus on relâche les contraintes sur p(x) pour gagner en flexibilité. La diffusion est rangée avec les densités approchées car elle s'entraîne avec une ELBO.

## Densité explicite et calculable exactement

Ces modèles écrivent p\_θ(x) sous une forme qu'on peut calculer exactement, donc on maximise directement la vraisemblance. Le prix à payer : des contraintes fortes sur l'architecture.

### Modèles autorégressifs

On découpe x en composantes (pixels, tokens) et on applique la règle de la chaîne des probabilités, sans aucune approximation :

```latex
p_\theta(x) = \prod_{i=1}^{d} p_\theta(x_i \mid x_1, \ldots, x_{i-1})
```

Chaque facteur est prédit par un réseau (RNN, PixelCNN, Transformer masqué). Exemples : PixelCNN, WaveNet, la famille GPT.

- **Forces** : vraisemblance exacte, entraînement simple et stable, excellente qualité (c'est la base des LLM).
- **Faiblesses** : génération séquentielle, donc lente (d étapes pour d composantes) ; il faut choisir un ordre arbitraire des composantes ; pas d'espace latent explicite.

### Normalizing flows

On part d'un bruit simple z \~ N(0, I) et on le transforme par une fonction f inversible : x = f(z). La formule du changement de variables donne la densité exacte :

```latex
\log p_\theta(x) = \log p_Z\big(f^{-1}(x)\big) + \log \left| \det \frac{\partial f^{-1}(x)}{\partial x} \right|
```

Tout l'enjeu est de concevoir des couches inversibles dont le déterminant du jacobien est facile à calculer (couches de couplage, matrices triangulaires). Exemples : RealNVP, Glow.

- **Forces** : vraisemblance exacte, échantillonnage en une passe, inférence exacte de z.
- **Faiblesses** : z doit avoir la même dimension que x ; les contraintes d'inversibilité limitent l'expressivité ; qualité d'image historiquement en dessous des GAN et de la diffusion.

## Densité explicite mais approchée

Ici, p\_θ(x) est bien définie, mais on ne peut pas la calculer exactement. On optimise donc une approximation : une borne inférieure ou un estimateur.

### Variational Autoencoders (VAE)

On suppose que x est généré à partir d'une variable latente z : on tire z \~ p(z), puis x \~ p\_θ(x | z) via un décodeur. La vraisemblance demande d'intégrer sur tous les z possibles, ce qui est intraitable. On introduit donc un encodeur q\_φ(z | x) qui approche le vrai postérieur, et on maximise l'ELBO (Evidence Lower BOund) :

```latex
\log p_\theta(x) \geq \underbrace{\mathbb{E}_{q_\phi(z \mid x)}\left[\log p_\theta(x \mid z)\right]}_{\text{reconstruction}} - \underbrace{\mathrm{KL}\big(q_\phi(z \mid x) \,\|\, p(z)\big)}_{\text{régularisation}}
```

Le terme de reconstruction pousse le décodeur à bien reconstruire x ; le terme KL garde l'espace latent proche de la loi a priori N(0, I). L'astuce de reparamétrisation (z = μ + σ·ε, avec ε \~ N(0, I)) permet de rétropropager le gradient à travers le tirage de z.

- **Forces** : espace latent structuré et utile, échantillonnage rapide, entraînement stable.
- **Faiblesses** : on optimise une borne, pas la vraie vraisemblance ; les échantillons sont souvent flous (effet de moyenne de la perte de reconstruction).

### Modèles à énergie (EBM)

On définit une fonction d'énergie E\_θ(x), faible pour les données réalistes, et une densité :

```latex
p_\theta(x) = \frac{e^{-E_\theta(x)}}{Z_\theta}, \qquad Z_\theta = \int e^{-E_\theta(x)} \, dx
```

La constante de normalisation Z\_θ est intraitable. On contourne le problème avec des méthodes d'échantillonnage MCMC (dynamique de Langevin) ou de la contrastive divergence.

- **Forces** : très grande liberté dans le choix de E\_θ (n'importe quel réseau).
- **Faiblesses** : entraînement et échantillonnage coûteux et délicats à cause de Z\_θ et des MCMC.

Les EBM sont importants conceptuellement : ils mènent directement aux modèles de score, puis à la diffusion.

## Densité implicite : les GAN

Un GAN ne définit jamais p\_θ(x) : il apprend seulement à produire des échantillons. Un générateur G transforme un bruit z en image G(z), et un discriminateur D apprend à distinguer les vraies données des fausses. Les deux jouent un jeu minimax :

```latex
\min_G \max_D \; \mathbb{E}_{x \sim p_{data}}\left[\log D(x)\right] + \mathbb{E}_{z \sim p(z)}\left[\log\big(1 - D(G(z))\big)\right]
```

À l'optimum du discriminateur, ce jeu revient à minimiser la divergence de Jensen-Shannon entre p\_data et p\_G. Des variantes changent la distance utilisée (WGAN avec la distance de Wasserstein). Exemples : DCGAN, StyleGAN, BigGAN.

- **Forces** : échantillons très nets et réalistes, génération en une seule passe (très rapide).
- **Faiblesses** : pas de vraisemblance, donc difficile à évaluer (on utilise des métriques comme le FID) ; entraînement instable ; mode collapse (le générateur ne couvre qu'une partie des données, d'où une faible diversité).

## Diffusion, score et flow matching

Ces modèles, aujourd'hui dominants pour l'image, l'audio et la vidéo, apprennent à inverser une dégradation progressive des données. Au lieu de générer x d'un coup, on le construit en de nombreuses petites étapes de débruitage.

### Modèles de diffusion (DDPM)

1. **Processus avant (fixe)** : on ajoute du bruit gaussien à x₀ sur T étapes, jusqu'à obtenir x\_T qui est un bruit pur.
2. **Processus inverse (appris)** : un réseau ε\_θ apprend à prédire le bruit présent dans x\_t, pour remonter de x\_T vers x₀.

L'objectif d'entraînement se simplifie en une simple régression :

```latex
\mathcal{L} = \mathbb{E}_{x_0, \, t, \, \varepsilon}\left[ \left\| \varepsilon - \varepsilon_\theta(x_t, t) \right\|^2 \right], \qquad x_t = \sqrt{\bar\alpha_t}\, x_0 + \sqrt{1 - \bar\alpha_t}\, \varepsilon
```

Théoriquement, c'est un VAE hiérarchique à T couches latentes, entraîné avec une ELBO.

### Vue « score » (score-based models)

Le score est le gradient de la log-densité, ∇\_x log p(x). Il a un gros avantage : la constante Z\_θ des EBM disparaît en dérivant. On apprend s\_θ(x, t) ≈ ∇\_x log p\_t(x) par score matching, puis on échantillonne avec la dynamique de Langevin. Song et al. ont montré que diffusion et score matching sont deux faces du même cadre, formulé avec des équations différentielles stochastiques (SDE).

### Flow matching

Généralisation récente : on apprend directement un champ de vitesse v\_θ(x, t) qui transporte le bruit vers les données le long de trajectoires simples (souvent des lignes droites). Cela relie la diffusion aux normalizing flows en temps continu, avec moins d'étapes de génération.

- **Forces** : qualité et diversité excellentes, entraînement stable (simple régression), conditionnement facile (texte vers image).
- **Faiblesses** : génération lente car itérative (des dizaines à des centaines d'étapes), même si la distillation et les solveurs rapides réduisent ce coût.

## Récapitulatif

On résume souvent les compromis par un « trilemme » : qualité des échantillons, diversité (couverture des modes) et vitesse de génération. Les GAN sacrifient la diversité, les VAE la qualité, la diffusion la vitesse.

| Famille | Densité | Objectif d'entraînement | Vitesse de génération | Qualité | Diversité | Espace latent |
| --- | --- | --- | --- | --- | --- | --- |
| Autorégressif | Exacte | Vraisemblance | Lente (séquentielle) | Élevée | Élevée | Non |
| Normalizing flow | Exacte | Vraisemblance | Rapide | Moyenne | Élevée | Oui (même dimension que x) |
| VAE | Approchée | ELBO | Rapide | Moyenne (flou) | Élevée | Oui (compact) |
| Modèle à énergie | Non normalisée | Contrastive divergence, MCMC | Lente (MCMC) | Variable | Moyenne | Non |
| GAN | Implicite | Jeu adversarial | Très rapide | Très élevée | Faible (mode collapse) | Oui (non inversible) |
| Diffusion, score, flow matching | Approchée (ELBO) ou via ODE | Débruitage, score matching | Lente (itérative) | Très élevée | Élevée | Oui (bruit, même dimension) |

Pour réviser, retiens une seule question par famille : comment contourne-t-elle le calcul de p(x) ? Les autorégressifs factorisent, les flows inversent, les VAE bornent, les EBM ignorent la normalisation, les GAN s'en passent, et la diffusion découpe le problème en petites étapes de débruitage.
