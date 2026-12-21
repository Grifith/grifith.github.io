---
title: "Why Your AI Reads Like a Detective With Eight Brains"
date: 2025-04-17
summary: "In our previous newsletter, we explored the evolution of self-attention and how to compute a base context vector using a simplified self-attention mechanism. In this edition, we’ll take it a step further by diving into…"
draft: false
templateEngineOverride: md
series: "Learn, Share, Grow"
originalUrl: "https://www.linkedin.com/pulse/why-your-ai-reads-like-detective-eight-brains-grifith-mathew-zkkie"
cover: "/assets/images/posts/why-your-ai-reads-like-a-detective-with-eight-brains/cover.svg"
---

### "The 'laughing head' emerges! Finally, an AI that gets me... or at least, gets something"

**In our previous newsletter**, we explored the evolution of self-attention and how to compute a base context vector using a simplified self-attention mechanism. In this edition, we’ll take it a step further by diving into **trainable weights**, **causal attention**, **multi-head attention**.

## Self-Attention with Trainable Weights

This is the self-attention mechanism used in the original Transformer architecture, GPT models, and many other leading large language models (LLMs). Often referred to as **scaled dot-product attention**, this approach still revolves around computing context vectors as weighted sums over input vectors—but with a critical upgrade: **trainable weight matrices(tunable parameters)**.It’s a linear transformation of changing the basis of the original vector space.*Q*=*XWq,K*=*XWk,V*=*XWv*

This transformation is essentially a linear projection, altering the basis of the original vector space. Instead of hardcoding a formula (as you might in physics), we let the model **learn the optimal projection** through training.

After computing attention scores (dot products of queries and keys), we transform these scores into **attention weights** using the **softmax function**. But before applying softmax, the scores are **scaled** by the square root of the embedding dimension of the keys:

This scaling helps with numerical stability during training. Without it, especially in models with high-dimensional embeddings (often &gt;1000 in LLMs like GPT), the dot products become large. When these large values are passed through softmax, it behaves almost like a step function, producing **very small gradients**. This can lead to slow learning or even training failure.

By normalizing the scores with the square root of the embedding size, we mitigate this issue—hence the name **scaled dot-product attention**.

<figure>
  <img src="/assets/images/posts/why-your-ai-reads-like-a-detective-with-eight-brains/01.png" alt="Figure 1" loading="lazy">
</figure>

Finally we compute context vector as a weighted sum over the value vectors. Here, the attention weights serve as a weighting factor that weighs the respective importance of each value vector. We can use matrix multiplication to obtain the output in one step:

context_vec_2 = attn_weights_2 @ values.

Entire process is explained below.

<figure>
  <img src="/assets/images/posts/why-your-ai-reads-like-a-detective-with-eight-brains/02.png" alt="Figure 2" loading="lazy">
</figure>

## Step-by-Step: Self-Attention in Action

Let’s walk through how self-attention works using the sentence:

“**A fluffy blue creature roamed the verdant forest**”

We start with an **input matrix X ∈ ℝ⁸ˣ⁸** (8 tokens, each with 8-dimensional embeddings).

**Weight Matrices** :- Given an output embedding size(d_out) as 4

- **Wq** ∈ ℝ⁸ˣ⁴ (Shape: 8x4)
- **Wk** ∈ ℝ⁸ˣ⁴ (Shape: 8x4)
- **Wv** ∈ ℝ⁸ˣ⁴ (Shape: 8x4)

### Step1:Compute Q,K,V vectors

The first step is to project the input matrix X into three different spaces(Matrix multiplication- the linear transformations): Query, Key, and Value vectors.

Q=X×Wq(Shape: 8x4) ℝ⁸ˣ⁴

K=X×Wk(Shape: 8x4) ℝ⁸ˣ⁴

V=X×Wv(Shape: 8x4) ℝ⁸ˣ⁴

### Step2:- Compute Attention Scores:-

This is done by calculating the dot product of the Query matrix Q with the transpose of the Key matrix KT

attn_scores=Q× KT(Shape: 8x8)**ℝ⁸ˣ⁸**

<figure>
  <img src="/assets/images/posts/why-your-ai-reads-like-a-detective-with-eight-brains/03.png" alt="Figure 3" loading="lazy">
</figure>

### Step3:- Apply Softmax to Get Attention Weights

<figure>
  <img src="/assets/images/posts/why-your-ai-reads-like-a-detective-with-eight-brains/04.png" alt="Figure 4" loading="lazy">
</figure>

<figure>
  <img src="/assets/images/posts/why-your-ai-reads-like-a-detective-with-eight-brains/05.png" alt="Figure 5" loading="lazy">
</figure>

### Step4:- Compute the Context Vectors

Multiplying the attention weights with the Value matrix V. This step results in a weighted sum of the value vectors, where the weights come from the attention mechanism.

The resulting context vectors (of shape 8x4) represent a summary of the entire sentence, with each word’s context vector being influenced by the attention scores from all other words.

Context Vector=softmax(QKT)V=**ℝ⁸ˣ⁸**×ℝ⁸ˣ⁴=ℝ⁸ˣ⁴

<figure>
  <img src="/assets/images/posts/why-your-ai-reads-like-a-detective-with-eight-brains/06.png" alt="Figure 6" loading="lazy">
</figure>

<figure>
  <img src="/assets/images/posts/why-your-ai-reads-like-a-detective-with-eight-brains/07.png" alt="Figure 7" loading="lazy">
</figure>

## Hiding future words with causal attention

In many LLM tasks, especially those involving next-token prediction, it’s crucial that the model only considers tokens **before or at the current position**. This is where **causal attention**—also known as **masked attention**—comes in.

Unlike standard self-attention (which attends to the entire input sequence), causal attention **restricts each token's view to past and present tokens only**. This ensures that the model doesn't "peek into the future" during training or inference.

The mechanism involves applying a **mask** to the attention score matrix:

- Values **above the diagonal** are set to a large negative number (typically −∞).
- When passed through **softmax**, these values effectively become zero, preventing any attention to future tokens.

<figure>
  <img src="/assets/images/posts/why-your-ai-reads-like-a-detective-with-eight-brains/08.png" alt="Figure 8" loading="lazy">
</figure>

## Masking additional attention weights with dropout

**Dropout** is a regularization technique where certain units are randomly "dropped" during training to prevent overfitting. In Transformer models like GPT, dropout is applied to the **attention weights**—either right after they're computed or after applying them to the value vectors(Note: Dropout is only active during training.)

## Extending single-head attention to multi-head attention

Implementing multi-head attention involves creating multiple instances of the self-attention mechanism each with its own weights,and then combining their outputs. Using multiple instances of the self-attention mechanism can be computationally intensive, but it’s crucial for the kind of complex pattern recognition that models like transformer-based LLMs are known for. In a multi-head attention module with two heads(as shown below), we now have two value weight matrices: Wv1 and Wv2. The same applies to the other weight matrices, WQ and Wk. We obtain two sets of context vectors Z1 and Z2 that we can combine into a single context vector matrix Z.

<figure>
  <img src="/assets/images/posts/why-your-ai-reads-like-a-detective-with-eight-brains/09.png" alt="Figure 9" loading="lazy">
</figure>

<figure>
  <img src="/assets/images/posts/why-your-ai-reads-like-a-detective-with-eight-brains/10.png" alt="Figure 10" loading="lazy">
</figure>

The main idea behind multi-head attention is to run the attention mechanism multiple times (in parallel) with different, learned linear projections.

**In our next newsletter, we’ll dive deeper into the feedforward networks, residual (shortcut) connections used to tackle the vanishing gradient problem, how linear and attention layers are connected within Transformer blocks, and explore the pretraining and fine-tuning stages of large language models (LLMs).**
