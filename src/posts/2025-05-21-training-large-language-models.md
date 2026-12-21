---
title: "Training Large Language Models: From Foundations to Fine-Tuning"
date: 2025-05-21
summary: "\"Give a toddler crayons and they'll eat them. Give a model the internet and it’ll train on Reddit. Then you wonder why you have to fine-tune it like a misbehaving child in public.\""
draft: false
templateEngineOverride: md
series: "Learn, Share, Grow"
originalUrl: "https://www.linkedin.com/pulse/training-large-language-models-from-foundations-grifith-mathew-z2ipe"
cover: "/assets/images/posts/training-large-language-models/cover.jpg"
---

"*Give a toddler crayons and they'll eat them. Give a model the internet and it’ll train on Reddit. Then you wonder why you have to fine-tune it like a misbehaving child in public*."

In our earlier newsletters, we covered the foundational components of large language models (LLMs), including attention mechanisms, normalization techniques, residual connections, and transformer architecture. Today, we’re diving deeper into the full training lifecycle—exploring loss functions, optimization algorithms, decoding methods, and the nuances of fine-tuning. Whether you're a machine learning enthusiast or simply curious about how AI systems like ChatGPT are developed, this edition has something for you.

<figure>
  <img src="/assets/images/posts/training-large-language-models/01.png" alt="Figure 1" loading="lazy">
</figure>

At the heart of LLM training lies a simple idea: models learn by predicting the next word or character in a sequence, using the surrounding context as their guide. This process is powered by architectures such as RNNs, LSTMs, and, most notably, Transformers.

- During training, the model’s predictions are compared to the actual text using a loss (or cost) function, typically cross-entropy loss. This quantifies how far off the predictions are from reality.
- An optimizer then updates the model’s parameters to minimize this loss, gradually improving the model’s ability to generate coherent and contextually appropriate text.

## Understanding Loss Functions and Backpropagation

### Cost/Loss Functions

Loss functions measure how well the model’s predictions match the true data. The most common for language models is cross-entropy loss, which compares the predicted probability distribution over tokens to the true distribution.

## Backpropagation

To improve, the model needs to know how to adjust its parameters. This is done by calculating gradients—the sensitivity of the loss to each parameter—using **the chain rule from calculus**. Gradients are propagated backward through the network (**backpropagation**), allowing the optimizer to update weights and biases in the right direction as below.

<figure>
  <img src="/assets/images/posts/training-large-language-models/02.png" alt="Figure 2" loading="lazy">
</figure>

## Quick Recap: Neural Networks

For a given example with target value y, the cost is often calculated as:(a^(L) - y)^2,where a^(L) is the final activation of the network, computed as:

- a^(L) = σ(w^(L) \* a^(L-1) + b^(L))

Here, σ denotes a non-linear activation function (such as sigmoid or ReLU), w^(L) is the weight matrix for the final layer, a^(L-1) is the activation from the previous layer, and b^(L) is the bias term.

To understand how the cost function changes in response to small adjustments in the weights w^(L), we apply the **chain rule to compute the derivative** of the cost C with respect to w^(L). This procedure captures how variations in weights, biases, and activations collectively influence the network's output.

The contribution of each weight to the overall cost is proportional to the activation of the preceding neuron—an idea encapsulated by the principle: "**neurons that fire together, wire together**." By iteratively applying this computation across all layers, we implement the backpropagation algorithm as follows.

<figure>
  <img src="/assets/images/posts/training-large-language-models/03.png" alt="Figure 3" loading="lazy">
</figure>

## Optimization Algorithms: From Gradient Descent to Adam

### Gradient Descent(GD)

- is an optimization algorithm used to find the **local minimum** of a cost function by iteratively updating weights and biases to reduce the cost and improve model performance. The core idea is to iteratively adjust your position in the direction where the function decreases most rapidly, which is the negative direction of the gradient (or the slope, in one dimension). The size of the step is controlled by a parameter called the **learning rate.**
- Unlike standard Gradient Descent (GD), which uses the entire dataset to compute gradients in each iteration, Stochastic Gradient Descent (SGD) updates the model parameters using gradients computed from randomly selected individual training examples, repeating this process until a predefined stopping criterion is met
- **Analogy** -Think of a hiker trying to reach the bottom of a valley. At each point, the hiker checks the steepness of the slope and takes a small step downhill. By always moving in the direction of steepest descent, the hiker eventually reaches the lowest point in the valley.

<figure>
  <img src="/assets/images/posts/training-large-language-models/04.png" alt="Figure 4" loading="lazy">
</figure>

<figure>
  <img src="/assets/images/posts/training-large-language-models/05.png" alt="Figure 5" loading="lazy">
</figure>

### Adam (Adaptive Moment Estimation)

is a widely used **optimization** algorithm in deep learning, designed to improve training speed, stability, and efficiency compared to traditional methods like Gradient Descent(GD)/Stochastic Gradient Descent (SGD). Adam adapts the learning rate for each model parameter individually by maintaining exponentially decaying averages of both past gradients (first moment-mean) and squared gradients (second moment- uncentered variance). It combines the benefits of **Momentum** (which accelerates convergence by smoothing updates) and **RMSProp** (which adapts learning rates to recent gradient magnitudes), making it effective for navigating complex loss landscape.

### The True Cost of Pretraining LLMs

Training a state-of-the-art LLM is resource-intensive. For example, pretraining the 7-billion parameter Llama 2 model required:

- 184,320 GPU hours on high-end A100 GPUs
- 2 trillion tokens processed
- Estimated cost: ~$690,000 (using 8xA100 AWS servers at $30/hour)

Given these demands, many practitioners use openly available pre-trained weights and focus on fine-tuning for specific tasks.

## The Training Lifecycle in Practice

A typical deep learning training loop (e.g., in PyTorch) involves:

- Iterating over batches in the training set for several epochs
- Calculating the loss for each batch
- Computing gradients and updating model weights to minimize loss

Training loss measures fit on the training data, while validation loss evaluates the model’s ability to generalize to new, unseen data.

<figure>
  <img src="/assets/images/posts/training-large-language-models/06.png" alt="Figure 6" loading="lazy">
</figure>

## Decoding strategies to control randomness

When generating text, LLMs use various decoding strategies to select the next token:

- Greedy Decoding: Always picks the most likely token (least random)
- Multinomial Sampling: Samples tokens based on their probabilities (most random)
- Top-k Sampling: Restricts choices to the top k most likely tokens, balancing randomness and determinism

**Temperature scaling** adjusts the sharpness of the probability distribution:

- Lower temperatures (e.g., 0.1) make the model more confident and deterministic
- Higher temperatures (e.g., 5) increase randomness and diversity in outputs

<figure>
  <img src="/assets/images/posts/training-large-language-models/07.png" alt="Figure 7" loading="lazy">
</figure>

## Fine-Tuning: Adapting LLMs for Specific Tasks

1\. Instruction Fine-Tuning

- Trains models to follow a wide range of user instructions
- Enhances versatility and interaction quality
- Requires larger datasets and more resources

2\. Classification Fine-Tuning

- Specializes models for tasks like sentiment analysis or spam detection
- Efficient and requires less data
- Limited to specific classes

### Case Study: Fine-Tuning for Spam Detection

<figure>
  <img src="/assets/images/posts/training-large-language-models/08.png" alt="Figure 8" loading="lazy">
</figure>

### Step-by-step process:

1. **Data Preparation**: Collect and label messages as “spam” or “not spam”. Tokenize and pad to uniform length.
1. **Model Modification**: **Replace the output layer** (as shown in the below figure ) with a classification head for two classes. Freeze lower layers to retain general knowledge.
1. **Fine-Tuning**: Train on the spam dataset, updating only the classification head and top layers. Use cross-entropy loss and monitor accuracy and loss.
1. **Evaluation**: Assess performance on a validation/test set using accuracy, precision, recall, and F1-score.
1. **Inference & Deployment**: Deploy the model to classify new messages; iterate and refine as needed.

<figure>
  <img src="/assets/images/posts/training-large-language-models/09.png" alt="Figure 9" loading="lazy">
</figure>

## Final Thoughts

Training and fine-tuning large language models is a complex but fascinating journey, blending mathematics, engineering, and creativity. By understanding the underlying principles, we can harness the power of LLMs for a wide range of real-world applications.
