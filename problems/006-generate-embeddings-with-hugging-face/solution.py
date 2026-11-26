
import torch
import numpy as np

def embed(sentences, tokenizer, model):
    # 1. Tokenize the sentences
    batch = tokenizer(
        sentences,
        padding=True,
        truncation=True,
        return_tensors="pt"
    )

    # 2. Run the model without calculating gradients
    with torch.no_grad():
        outputs = model(**batch)

    # 3. Get token embeddings
    token_embeddings = outputs.last_hidden_state

    # 4. Masked mean pooling
    attention_mask = batch["attention_mask"]

    mask = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()

    sum_embeddings = torch.sum(token_embeddings * mask, dim=1)
    sum_mask = torch.clamp(mask.sum(dim=1), min=1e-9)

    sentence_embeddings = sum_embeddings / sum_mask

    # 5. L2 normalization
    sentence_embeddings = torch.nn.functional.normalize(
        sentence_embeddings,
        p=2,
        dim=1
    )

    # 6. Convert to NumPy array
    return sentence_embeddings.cpu().numpy()
