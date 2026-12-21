---
title: "From Attention to Finesse: Unpacking the Mind of a Transformer"
date: 2025-05-04
summary: "“Like the mind chasing meaning, a thought first blooms wide —stretching its limbs to explore every possibility. Then, shaped by intuition and insight, it sharpens. Finally, it returns home distilled, a single spark from…"
draft: false
templateEngineOverride: md
series: "Learn, Share, Grow"
originalUrl: "https://www.linkedin.com/pulse/from-attention-finesse-unpacking-mind-transformer-grifith-mathew-ggtbe"
cover: "/assets/images/posts/from-attention-to-finesse/cover.svg"
---

“Like the mind chasing meaning, a thought first blooms wide —stretching its limbs to explore every possibility. Then, shaped by intuition and insight, it sharpens. Finally, it returns home distilled, a single spark from a forest of wonder — just as a transformer expands, activates, and refines”

As we continue our exploration of transformer-based language models, let’s briefly revisit the foundational ideas behind the attention mechanism which we have covered in the previous news letters.

## Recap: The Attention Layer

- **Contextual Representations**: Attention mechanisms enhance input representations by incorporating context from all other tokens.
- **Self-Attention**: Computes each token's representation as a weighted sum of all tokens in the input sequence.
- **Dot Product Attention**: Attention weights are calculated using dot products between vectors, capturing pairwise relevance efficiently.
- **Matrix Multiplication**: Used to implement attention operations compactly and at scale, replacing explicit loops.
- **Scaled Dot-Product Attention**: In LLMs, inputs are linearly projected into **queries (Q)**, **keys (K)**, and **values (V)** using trainable weights, then attention is computed using softmax(QKᵀ / √d_k) V.
- **Causal Masking**: Ensures autoregressive models don't attend to future tokens, preserving the left-to-right generation constraint.
- **Dropout in Attention**: Randomly drops attention weights during training to prevent overfitting.
- **Multi-Head Attention**: Runs several attention computations (heads) in parallel to capture diverse relationships, then concatenates their outputs.
- **Batched Computation**: enables parallel processing of all heads using stacked tensors and matrix operations for maximum efficiency and scalability.

We have already learned the multi-head attention mechanism, one of the core components of LLMs. Now, we will look into the other building blocks of an LLM and assemble them into a GPT-like model.

## Normalizing activations with layer normalization

Training deep neural networks with many layers can sometimes prove challenging due to problems like vanishing or exploding gradients. These problems lead to unstable training dynamics and make it difficult for the network to effectively adjust its weights, which means the learning process struggles to find a set of parameters (weights) for the neural network that minimizes the loss/cost function. The main idea behind layer normalization is to adjust the activations(outputs) of a neural network layer to have a mean of 0 and a variance of 1, also known as **unit variance**. This adjustment speeds up the convergence to effective weights and ensures consistent, reliable training.

*Layer normalization vs. batch normalization-If you are familiar with batch normalization, a common and traditional normalization method for neural networks, you may wonder how it compares to layer normalization.Batch normalization normalizes across the batch dimension, adjusting the activations based on the mean and variance of the entire batch. In contrast, layer normalization normalizes across the feature dimension, using statistics (mean and variance) calculated for each individual data point, rather than the whole batch.*

## Feed forward network with activations

A linear layer followed by the ReLU (Rectified Linear Unit) activation function is a standard configuration in neural networks. ReLU thresholds **negative inputs to zero**, ensuring that the layer only outputs positive values. It has become widely used in deep learning due to its simplicity and effectiveness across various architectures.

However, large language models (LLMs) often employ more advanced activation functions, such as **GELU (Gaussian Error Linear Unit) and SwiGLU (Swish-Gated Linear Unit)**. Both are **smoother and more complex** than ReLU. GELU, for instance, incorporates a Gaussian function, enhancing optimization during training by allowing more gradual adjustments to model parameters. ReLU's sharp corner at zero can complicate optimization in deep or complex networks. Unlike ReLU, which outputs zero for negative inputs, GELU permits small **non-zero values for negative inputs**, enabling neurons to contribute to learning, even with negative activations, but to a lesser degree than positive ones.

<figure>
  <img src="/assets/images/posts/from-attention-to-finesse/01.png" alt="Functions and Plotted Graphs" loading="lazy">
  <figcaption>Functions and Plotted Graphs</figcaption>
</figure>

Next, let’s use the GELU function to implement the small neural network module **FeedForward**, that we will be using in the LLM’s transformer.The FeedForward module is a small neural network consisting of two Linear layers and a GELU activation function.

<figure>
  <img src="/assets/images/posts/from-attention-to-finesse/02.png" alt="Figure 2" loading="lazy">
</figure>

<figure>
  <img src="/assets/images/posts/from-attention-to-finesse/03.png" alt="Figure 3" loading="lazy">
</figure>

Think of it like **expanding an idea** in your mind before summarizing it:

- First, you **expand** your thoughts (increase capacity)- (Linear Layer 1-projecting into bigger dimension).
- Then, process and refine them (GELU),
- Finally, **summarize** the key insight back to its original form (Linear Layer 2).

## Adding Shortcut connections

also known as s**kip or residual connections**, were introduced in deep networks, particularly in residual networks, to address the **vanishing gradient** problem. This problem occurs when gradients shrink as they propagate backward through layers, hindering effective training of earlier layers. Shortcut connections provide an alternative, shorter path for gradients by skipping one or more layers, achieved by adding the output of one layer to a later layer. This ensures better gradient flow during **backpropagation**, facilitating more efficient training. Backpropagation, which calculates gradients using the **chain rule of calculus**, updates weights by tracing the gradient from the output back to the input layer.We will delve deeper into this process in an upcoming newsletter on neural networks.

<figure>
  <img src="/assets/images/posts/from-attention-to-finesse/04.png" alt="Figure 4" loading="lazy">
</figure>

## Connecting attention and linear layers in a transformer block and How a GPT model looks like.

Below an overview of the GPT model architecture showing the flow of data through the GPT model.Starting from the bottom, tokenized text is first converted into token embeddings, which are then augmented with positional embeddings. This combined information forms a tensor that is passed through a series of transformer blocks shown in the center (each containing multi-head attention and feed forward neural network layers with dropout and layer normalization), which are stacked on top of each other and repeated 12 times.

<figure>
  <img src="/assets/images/posts/from-attention-to-finesse/05.png" alt="Figure 5" loading="lazy">
</figure>

### Predict and Append Model in LLM

<figure>
  <img src="/assets/images/posts/from-attention-to-finesse/06.png" alt="Figure 6" loading="lazy">
</figure>

### Summary

- **Layer Normalization** improves training stability by normalizing each layer’s outputs to maintain consistent mean and variance.
- **Shortcut Connections** (or residual connections) help combat vanishing gradients by allowing gradients to flow more easily through deep networks like LLMs.
- **Transformer Blocks**, the building units of GPT models, combine masked multi-head attention with feedforward layers using **GELU** activation for richer representations.
- **GPT Models** are large language models built by stacking many transformer blocks, resulting in architectures with **millions to billions of parameters**.

In our next newsletter, We'll explore the role of unsupervised pre-training, the structure of an efficient training loop, and best practices for evaluating LLM performance across various tasks. Additionally, we'll go through loading pretrained weights and fine-tuning LLMs for downstream classification objectives. Whether you're optimizing for accuracy or scalability, this deep dive will offer practical insights and strategies—don’t miss it!
