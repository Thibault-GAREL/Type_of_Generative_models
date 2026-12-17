# Types of Generative Models

![Type](https://img.shields.io/badge/type-learning%20notes-8B5CF6.svg)
![Topic](https://img.shields.io/badge/topic-generative%20models-blue.svg)

![License](https://img.shields.io/badge/license-MIT-green.svg)
![Contributions](https://img.shields.io/badge/contributions-welcome-orange.svg)

<p align="center">
  <img src="Asset/Logo.png" alt="Generating new data using past data" width="60%">
</p>

---

## 📝 Project Description

A generative model only sees examples of an unknown distribution, and must learn to draw new ones that look like them.

---

## 🗺️ How it works

### The families

| Family | What it does | Where you meet it |
|---|---|---|
| [**Autoregressive**](#1-autoregressive-models) | Generates data piece by piece, predicting each element from all the ones before it. | GPT for text, GPT-4o and HunyuanImage-3.0 for images |
| [**Normalizing flows**](#2-normalizing-flows) | Turns Gaussian noise into data through a chain of invertible transformations, which gives the exact likelihood. (this invertibility constraint limits the model's expressivity.) | RealNVP, Glow |
| [**VAE**](#3-variational-autoencoders-vae) | Encodes data into a compressed Gaussian latent space, then learns to rebuild it with a decoder, by maximizing a lower bound of the likelihood. | The VAEs of Stable Diffusion and FLUX, which compress the image into the latent space where diffusion runs |
| [**Energy-based**](#4-energy-based-models) | Gives an energy to every data point, low for likely data. The normalization constant cannot be computed, so training and sampling go through MCMC (explained just after). | RBM, IGEBM |
| [**GAN**](#5-gans) | Pits a generator, which turns noise into data, against a discriminator, which tries to tell real from fake. | StyleGAN by NVIDIA, behind the faces of [This Person Does Not Exist](https://thispersondoesnotexist.com) website (really stunning) |
| [**Diffusion and flow matching**](#6-diffusion-and-flow-matching) | Gradually turn Gaussian noise into data. Diffusion reverses a step by step noising, which amounts to [learning the score](#parameterizations-and-losses), and flow matching learns a velocity field that carries the noise straight to the data. | Stable Diffusion, FLUX |

<details>
<summary> What MCMC means, and why it is slow</summary>

MCMC stands for **Markov Chain Monte Carlo**. You start from a random point and change it little by little, each step depending only on the previous one, so that you end up drawing samples from the target distribution without ever knowing its normalization constant.
It needs many steps to converge, and that is why it is slow.

</details>

---

## ⚖️ What each family is good at

| Family | Used today | Quality | Diversity | Sampling | Training | Likelihood | Latent space | The catch |
|---|---|---|---|---|---|---|---|---|
| [**Autoregressive**](#1-autoregressive-models) | ![Dominant][dominant]<br>Text, and more and more images | ![High][high] | ![High][high] | ![Slow][slow] | ![Stable][stable] | ![Exact][exact] | No | Generation is sequential, one piece at a time |
| [**Normalizing flows**](#2-normalizing-flows) | ![Research][research]<br>Mostly research | ![Medium][medium] | ![High][high] | ![Fast][fast] | ![Stable][stable] | ![Exact][exact] | Yes, same size as x | Invertibility limits what the model can express |
| [**VAE**](#3-variational-autoencoders-vae) | ![Widely used][widely-used]<br>Latent compression inside image and video generators | ![Medium][medium] | ![High][high] | ![Fast][fast] | ![Stable][stable] | ![Lower bound][bound] | Yes, compact | Images often come out a bit blurry |
| [**Energy-based**](#4-energy-based-models) | ![Research][research]<br>Mostly research | ![Variable][variable] | ![Medium][medium] | ![Very slow][very-slow] | ![Hard and costly][hard] | ![Unnormalized][unnormalized] | No | Training and sampling both need long MCMC chains |
| [**GAN**](#5-gans) | ![Niche][niche]<br>Tasks that need speed (super resolution, real time) | ![Very high][very-high] | ![Low][low] | ![Very fast][very-fast] | ![Unstable][unstable] | ![None][none] | Yes, not invertible | Unstable training, and mode collapse |
| [**Diffusion and flow matching**](#6-diffusion-and-flow-matching) | ![Dominant][dominant]<br>Images, video and audio | ![Very high][very-high] | ![High][high] | ![Slow][slow] | ![Stable][stable] | ![Exact via ODE][ode] | Yes, noise of the same size as x | Generation takes many steps |

![Bad][legend-bad] ![Average][legend-average] ![Good][legend-good] ![Brilliant !!][legend-brilliant] like the move ratings of a chess game.

[dominant]: https://img.shields.io/badge/Dominant-26C2A3?style=flat-square
[widely-used]: https://img.shields.io/badge/Widely%20used-81B64C?style=flat-square
[niche]: https://img.shields.io/badge/Niche-E6912C?style=flat-square
[research]: https://img.shields.io/badge/Research-CA3431?style=flat-square
[very-high]: https://img.shields.io/badge/Very%20high-26C2A3?style=flat-square
[high]: https://img.shields.io/badge/High-81B64C?style=flat-square
[medium]: https://img.shields.io/badge/Medium-E6912C?style=flat-square
[variable]: https://img.shields.io/badge/Variable-E6912C?style=flat-square
[low]: https://img.shields.io/badge/Low-CA3431?style=flat-square
[very-fast]: https://img.shields.io/badge/Very%20fast-26C2A3?style=flat-square
[fast]: https://img.shields.io/badge/Fast-81B64C?style=flat-square
[slow]: https://img.shields.io/badge/Slow-E6912C?style=flat-square
[very-slow]: https://img.shields.io/badge/Very%20slow-CA3431?style=flat-square
[stable]: https://img.shields.io/badge/Stable-81B64C?style=flat-square
[unstable]: https://img.shields.io/badge/Unstable-CA3431?style=flat-square
[hard]: https://img.shields.io/badge/Hard%20and%20costly-CA3431?style=flat-square
[exact]: https://img.shields.io/badge/Exact-26C2A3?style=flat-square
[ode]: https://img.shields.io/badge/Exact%20via%20ODE-81B64C?style=flat-square
[bound]: https://img.shields.io/badge/Lower%20bound-E6912C?style=flat-square
[unnormalized]: https://img.shields.io/badge/Unnormalized-E6912C?style=flat-square
[none]: https://img.shields.io/badge/None-CA3431?style=flat-square
[legend-bad]: https://img.shields.io/badge/Bad-CA3431?style=flat-square
[legend-average]: https://img.shields.io/badge/Average-E6912C?style=flat-square
[legend-good]: https://img.shields.io/badge/Good-81B64C?style=flat-square
[legend-brilliant]: https://img.shields.io/badge/Brilliant%20!!-26C2A3?style=flat-square


**Today**, autoregressive models rule text and are gaining ground on images, while diffusion and flow matching rule high quality images, video and audio. VAEs mostly serve to compress data into a latent space, GANs are kept for tasks that need speed, and normalizing flows and energy-based models stay mostly in research.

<p align="center">
  <img src="Asset/Diffusion%20models%20vs%20GANs%20vs%20VAEs.png" alt="The generative learning trilemma: sample quality, fast sampling and diversity" width="70%">
  <br>
  <sub>The generative learning trilemma, from <a href="https://arxiv.org/abs/2112.07804">Xiao et al. (2022)</a></sub>
</p>

<p align="center">
  <img src="Asset/Comparison%20of%203%20categories%20of%20generative%20models%20-%20GAN%20vs%20VAE%20vs%20Flow-based%20generative%20models%20-%20lilian%20weng%20blog.png" alt="GAN, VAE and flow-based models side by side" width="65%">
  <br>
  <sub>GAN, VAE and flow side by side, from Lilian Weng's blog</sub>
</p>

No family wins every column: GANs give up diversity, VAEs give up quality, and diffusion gives up speed.

---

## 🧬 The six families



### 1. Autoregressive models

<p align="center">
  <img src="Asset/Autoregressive%20Models%20for%20NLP.webp" alt="Autoregressive next token prediction on a sentence" width="50%">
</p>

An autoregressive model generates data piece by piece, predicting each element from all the ones before it. This is the chain rule, so it is always true:

$$p(x^1, \dots, x^L \mid h) = p(x^1 \mid h) \prod_{i=1}^{L-1} p(x^{i+1} \mid x^{\le i}, h)$$

with $h$ the context (the prompt for example) and $L$ the sequence length. An image can be built:

- **pixel by pixel**, like PixelCNN
- **token by token**, like VQGAN or GPT-4o
- **scale by scale**, like VAR

<p align="center">
  <img src="Asset/Autoregressive%20Models%20-%20PixelCNN.png" alt="PixelCNN predicts a distribution over the 256 values of a pixel" width="50%">
  <br>
  <sub>Pixel by pixel: each new pixel gets a distribution over its 256 values, given the pixels already generated</sub>
</p>

<p align="center">
  <img src="Asset/Autoregressive%20models%20-%20token%20by%20token%20-%20Next%20Token%20Prediction%20Towards%20Multimodal%20Intelligence%20-%20A%20Comprehensive%20Survey%20-%20Figure%202.png" alt="Images, audio and video are turned into tokens, then a Transformer predicts the next token" width="90%">
  <br>
  <sub>Token by token: the image is cut into tokens, then a Transformer predicts the next one, from the survey <i>Next Token Prediction Towards Multimodal Intelligence</i></sub>
</p>

<p align="center">
  <img src="Asset/Autoregressive%20models%20-%20scale%20-%20Visual%20Autoregressive%20Modeling%20-%20Scalable%20Image%20Generation%20via%20Next-Scale%20Prediction%20-%20Figure%202.png" alt="Next token, next image token and next scale prediction" width="90%">
  <br>
  <sub>Scale by scale: VAR predicts the whole image at a finer resolution at each step, from <i>Visual Autoregressive Modeling</i> (Tian et al., 2024)</sub>
</p>

### 2. Normalizing flows

<p align="center">
  <img src="Asset/Normalizing%20Flow%20schema%20-%20Fonction%20distribution%20to%20real%20image.png" alt="A normalizing flow turns Gaussian noise into an image through invertible transformations" width="85%">
</p>

A normalizing flow turns Gaussian noise into data through a chain of invertible transformations, which gives the exact likelihood, but this invertibility constraint limits the model's expressivity.

<p align="center">
  <img src="Asset/Normalizing%20flow%20model%20-%20simple%20distribution%20to%20complexe%20one%20-%20lilian%20weng%20blog.png" alt="A chain of invertible functions turns a simple density into a complex one" width="90%">
  <br>
  <sub>The same chain written with densities, from Lilian Weng's blog</sub>
</p>

### 3. Variational autoencoders (VAE)

<p align="center">
  <img src="Asset/VAE%20-%20By%20Roger%20Yong%20Medium.webp" alt="VAE encoder, latent z sampled with the reparameterization trick, and decoder" width="65%">
  <br>
  <sub>From Roger Yong on Medium</sub>
</p>

A VAE encodes data into a compressed Gaussian latent space, then learns to rebuild it with a decoder by maximizing a lower bound of the likelihood, but it often produces slightly blurry images.

(In a VAE, the encoder predicts a mean and a standard deviation for each input. We sample epsilon from a standard Gaussian and compute z = mu + sigma * epsilon, so the randomness is isolated in epsilon and gradients can flow through mu and sigma.)

### 4. Energy-based models

<p align="center">
  <img src="Asset/EBM.jpg" alt="An energy landscape where the data sits in the low energy valleys" width="60%">
</p>

An energy-based model gives an energy to every data point, low for likely data, but its normalization constant cannot be computed, so training and sampling go through a slow and costly MCMC.

### 5. GANs

<p align="center">
  <img src="Asset/GAN.png" alt="A generator turns noise into fake data, a discriminator tells real from fake" width="85%">
</p>

A GAN pits a generator, which turns noise into data, against a discriminator, which tries to tell real from fake. It produces sharp images in a single pass, but its training is unstable and prone to mode collapse.

<p align="center">
  <img src="Asset/Train%20a%20GAN%20-%20%20Ermon%20and%20Song.png" alt="The generator distribution moves onto the data distribution while the discriminator flattens" width="80%">
  <br>
  <sub>Training pulls the generator (green) onto the data (red dotted) until the discriminator (blue) can no longer tell them apart, from Ermon and Song</sub>
</p>

<p align="center">
  <img src="Asset/GAN%20-%20Adam%20optimizer%20-%20Mirantha%20Jayathilaka.png" alt="GAN losses oscillating during training" width="70%">
  <br>
  <sub>Unstable training: the losses keep oscillating instead of settling, from Mirantha Jayathilaka</sub>
</p>

<p align="center">
  <img src="Asset/GAN%20-%20Mode%20Collapse%20-%20Arjovsky%20et%20al.%20%282017%29.png" alt="Generated samples where the same image comes back several times" width="90%">
  <br>
  <sub>Mode collapse: the same image comes back again and again (boxed), from Arjovsky et al. (2017)</sub>
</p>

### 6. Diffusion and flow matching

Diffusion and flow matching models gradually turn Gaussian noise into data. Diffusion reverses a step by step noising, which amounts to learning the score, and flow matching learns a velocity field that carries the noise straight to the data.

<p align="center">
  <img src="Asset/Diffusion%20vs%20Flow%20Matching%20vs%20Rectified%20Flow%20Matching.jpg" alt="Diffusion follows a noisy path, flow matching a smooth one, rectified flow a straight one" width="55%">
  <br>
  <sub>Diffusion follows a noisy path, flow matching a smooth one, and rectified flow a straight line</sub>
</p>

#### Denoising diffusion models

<p align="center">
  <img src="Asset/Diffusion%20models.jpg" alt="Forward diffusion turns an image into noise, reverse diffusion turns noise back into an image" width="65%">
  <br>
  <sub>Forward diffusion adds noise step by step, reverse diffusion learns to remove it</sub>
</p>

$$X_t = \alpha_t X_0 + \sigma_t X_1$$

$X_0$ is a real data point, $X_1 \sim \mathcal{N}(0, I)$ is pure noise, and $X_t$ is the mix of both at time $t$. $\alpha_t$ is the share of data (from 1 to 0) and $\sigma_t$ the share of noise (from 0 to 1). The linear schedule is $\alpha_t = 1 - t$ and $\sigma_t = t$.

<p align="center">
  <img src="Asset/Diffusion%20models%20-%20The%20marginal%20distributions%20p_t.png" alt="The marginal distributions p_t, from a data distribution with three modes to a single Gaussian" width="75%">
  <br>
  <sub>The marginal distributions p<sub>t</sub>: from the data (t = 0) to a standard Gaussian (t = 1), from the course</sub>
</p>

#### From interpolation to flow matching

<p align="center">
  <img src="Asset/Diffusion%20-%20Interpolation%20paths%20and%20ODE%20trajectories.png" alt="Interpolation paths that cross on the left, ODE trajectories that never cross on the right" width="90%">
  <br>
  <sub>Left: each data point is mixed with its own noise, and the paths cross. Right: the ODE follows the average velocity, so the paths never cross, with the same p<sub>t</sub> at every time t, from the course</sub>
</p>

#### Parameterizations and losses

$$\mathcal{L} = \mathbb{E} \left\lVert f_\theta(X_t, t) - \text{target} \right\rVert^2$$

| The network predicts | Target | What it learns from $(x, t)$ |
|---|---|---|
| **Denoiser** | $X_0$ | $\mathbb{E}[X_0 \mid X_t = x]$ |
| **Noise** | $X_1$ | $\mathbb{E}[X_1 \mid X_t = x]$ |
| **Velocity** | $\dot\alpha_t X_0 + \dot\sigma_t X_1$ (time derivatives) | $\mathbb{E}[X_1 - X_0 \mid X_t = x]$ with the linear schedule |
| **Score** | $-X_1 / \sigma_t$ | $\nabla_x \log p_t(x)$ |

All four hold the same information: knowing one gives the other three.

**Score matching** learns the score, the gradient of the log density. The normalization constant disappears in the derivative, which is also how it trains energy-based models.

<p align="center">
  <img src="Asset/Diffusion%20-%20Learn%20with%20clean%20or%20noise%2C%20velocity%2C%20score.png" alt="Size of the target against the noise level: flat for clean, noise and velocity, exploding near zero for the score" width="60%">
  <br>
  <sub>Size of each target: clean, noise and velocity stay stable, while the score explodes when there is almost no noise (t close to 0), from the course</sub>
</p>

**Today**, most image models predict the velocity (Stable Diffusion 3, FLUX), while the earlier ones predicted the noise (DDPM, Stable Diffusion 1.5).

#### Classifier-free guidance

Call the model twice, with and without the condition $y$ (the prompt for example), then push the prediction towards the condition with a weight $w$:

<p align="center">
  <img src="Asset/Classifier-free%20guidance%20-%20Formula%20and%20values%20of%20w.png" alt="The guided prediction starts from the unconditional one and moves towards the conditional one with a weight w" width="75%">
  <br>
  <sub>w = 0 ignores the condition, w = 1 follows it, and w &gt; 1 goes further, from the course</sub>
</p>

<p align="center">
  <img src="Asset/Classifier-free%20guidance%20-%20Effect%20of%20w.gif" alt="As w grows, the mode that fits the condition gets higher and narrower, and the other one disappears" width="70%">
  <br>
  <sub>As w grows, the mode that fits the condition y gets higher and narrower, and the other one disappears</sub>
</p>

<p align="center">
  <img src="Asset/Classifier-free%20guidance%20-%20Teapot%20from%20w%3D1%20to%20w%3D12.png" alt="The same teapot prompt with w = 1, 2, 4 and 12" width="90%">
  <br>
  <sub>A higher w follows the prompt better, but too high (w = 12) the colors saturate, from the course</sub>
</p>

<p align="center">
  <img src="Asset/Classifier-free%20guidance%20-%20Fox%20from%20w%3D1%20to%20w%3D12.png" alt="The same fox prompt with w = 1, 2, 4 and 12" width="90%">
  <br>
  <sub>Same effect here: at w = 12 the details are gone, from the course</sub>
</p>

#### Distilling diffusion models

<p align="center">
  <img src="Asset/Distillation%20-%20One%20step%20student.png" alt="The student jumps from noise to data in one step, while the teacher follows the whole path" width="50%">
  <br>
  <sub>A student learns to do in one step what the teacher does in many, from the course</sub>
</p>

<p align="center">
  <img src="Asset/Distillation%20-%20Progressive%20distillation.png" alt="Two teacher steps replaced by one student step" width="65%">
  <br>
  <sub>Progressive distillation: one student step replaces two teacher steps, from the course</sub>
</p>

**Consistency models**:

<p align="center">
  <img src="Asset/Consistency%20models%20-%20Every%20point%20maps%20to%20the%20same%20endpoint.png" alt="Several points of one ODE trajectory are all sent to the same endpoint" width="80%">
  <br>
  <sub>Every point of a trajectory is sent straight to the same endpoint, from the course</sub>
</p>

**Distribution matching distillation**: the student is trained to match the teacher's distribution rather than its paths ([Yin et al., 2023](https://arxiv.org/abs/2311.18828)).

**Rectified flows and reflow**:

<p align="center">
  <img src="Asset/Understanding%20InstaFlow-Rectified%20Flow.jpeg" alt="Trajectories get straighter after each reflow step, and the transport cost goes down" width="90%">
  <br>
  <sub>Reflow: retraining the flow on its own pairs straightens the paths and lowers the transport cost, from <a href="https://arxiv.org/abs/2209.03003">Liu et al. (2022)</a></sub>
</p>

#### Diffusion for text

Images are continuous, so the noise is Gaussian. Text is a sequence of tokens $X_0 \in [1, K]^L$ ($K$ the vocabulary size, $L$ the sequence length), so diffusion is often **discrete**: tokens get corrupted, and the model learns the reverse.

| Mechanism | Noise | Several tokens at once | Which tokens are generated |
|---|---|---|---|
| [**Autoregressive**](#1-autoregressive-models) | None | No, 2 tokens at once already means $K^2$ probabilities | Always the next one |
| **Uniform diffusion** | Random tokens from the vocabulary | Yes, each predicted separately | No mask here: any token can change again at each step |
| **Mask diffusion** | `[MASK]` tokens | Yes, each predicted separately | The masks with the best confidence score, or chosen by a learned policy |

<p align="center">
  <img src="Asset/Diffusion%20for%20text%20-%20Autoregressive%20vs%20uniform%20vs%20masked.png" alt="Autoregressive, uniform and masked diffusion filling the same sentence" width="80%">
  <br>
  <sub>Autoregressive adds one token per pass, uniform diffusion corrects any token, and mask diffusion fills the [M] in any order, from the course</sub>
</p>

**Speculative decoding** speeds up autoregressive models: a small model drafts 5 or 6 tokens, and the big one checks them in parallel.

Models to look at: [DiffusionGemma 26B](https://blog.google/innovation-and-ai/technology/developers-tools/diffusion-gemma-faster-text-generation/) and [Dream 7B](https://arxiv.org/abs/2508.15487) (discrete), [FLUNG 8B](https://bfl.ai/research/flung) (continuous, on token embeddings).

---

## 🧰 The tools

### 7. Measuring the gap between two distributions

Training a generative model always means choosing a distance between the model and the data, then shrinking it. Maximum likelihood shrinks the KL divergence, the vanilla GAN the Jensen-Shannon divergence, the WGAN the Wasserstein distance, and score matching the Fisher divergence.

<p align="center">
  <img src="Asset/Distances entre lois.webp" alt="Seven distances between the data distribution P and the model Q, as Q moves" width="80%">
  <br>
  <sub>Distances between the data P and the model Q<sub>θ</sub>: far apart, JS and TV go flat while Wasserstein still shows the way</sub>
</p>

### 8. Langevin dynamics

<p align="center">
  <img src="Asset/langevin-example.png" alt="Langevin samples on a mixture of two Gaussians with a step size too large and too small" width="95%">
  <br>
  <sub>The step size ε matters: too large and the samples scatter, too small and they are still stuck between the modes after 5000 iterations</sub>
</p>

Langevin dynamics samples from a density known only up to a constant: start from a random point, follow the gradient of the log density and add a bit of noise at every step. It is the MCMC behind energy-based models and the sampler of score-based diffusion.

---

<details>
<summary>📚 <b>My other learning notes</b></summary>

- [llm-harness](https://github.com/Thibault-GAREL/LLM_harness) (the agent loop that runs a trained model)
- [transformer-alternatives](https://github.com/Thibault-GAREL/Transformer_alternative) (what tries to replace attention once the KV cache stops fitting)
- [native-sparse-attention](https://github.com/Thibault-GAREL/Native_Sparse_Attention) (how DeepSeek makes attention read fewer tokens without losing quality)

</details>

---

## 📖 Inspiration / Sources

These notes are based on:
- the *Introduction to Generative Models* course, lecture slides by Alain Durmus, with Yazid Janati for diffusion (course)
- [Variational Autoencoder (VAE)](https://medium.com/geekculture/variational-autoencoder-vae-9b8ce5475f68), very clear and visual explanations (article)


Notes written by me 😎, Thibault GAREL - [Github](https://github.com/Thibault-GAREL)
