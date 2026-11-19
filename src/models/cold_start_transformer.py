"""Token-level fusion for cold-start forecasting with an observation mask and absent modalities.

Tokens: CLS, observed sales weeks, a context token (age, calendar), and optionally metadata,
image and text tokens. A token that is unobserved or absent is removed from attention with a
key padding mask, so a missing modality leaves the model identical to one never given it.
"""
import torch
from torch import nn

from src.models.sales_transformer import PositionalEncoding

TOKEN_TYPES = {'cls': 0, 'sales': 1, 'context': 2, 'meta': 3, 'image': 4, 'text': 5}


class ColdStartTransformer(nn.Module):
    def __init__(self, use_meta, use_image, use_text, meta_cardinalities, seq_len=12, pred_len=2,
                 image_dim=768, text_dim=384, d_model=64, nhead=4, num_layers=2, dim_feedforward=128,
                 dropout=0.1):
        super().__init__()
        self.use_meta, self.use_image, self.use_text = use_meta, use_image, use_text
        self.seq_len, self.pred_len, self.image_dim, self.text_dim = seq_len, pred_len, image_dim, text_dim
        self.sales_proj = nn.Linear(2, d_model)
        self.position = PositionalEncoding(d_model, max_len=seq_len)
        self.context_proj = nn.Linear(3, d_model)
        self.type_embedding = nn.Embedding(len(TOKEN_TYPES), d_model)
        self.cls_token = nn.Parameter(torch.zeros(1, 1, d_model))
        if use_meta:
            self.meta_embeddings = nn.ModuleList(nn.Embedding(n, d_model) for n in meta_cardinalities)
            self.meta_norm = nn.LayerNorm(d_model)
        if use_image:
            self.image_norm, self.image_proj = nn.LayerNorm(image_dim), nn.Linear(image_dim, d_model)
        if use_text:
            self.text_norm, self.text_proj = nn.LayerNorm(text_dim), nn.Linear(text_dim, d_model)
        layer = nn.TransformerEncoderLayer(d_model, nhead, dim_feedforward, dropout, batch_first=True)
        self.encoder = nn.TransformerEncoder(layer, num_layers, enable_nested_tensor=False)
        self.head = nn.Sequential(nn.Linear(d_model, 32), nn.ReLU(), nn.Dropout(dropout), nn.Linear(32, pred_len))

    def forward(self, history, observed, context, image=None, text=None, meta=None, present=None):
        batch = history.shape[0]
        type_weight = self.type_embedding.weight
        tokens = [self.cls_token.expand(batch, -1, -1) + type_weight[TOKEN_TYPES['cls']]]
        ignore = [torch.zeros(batch, 1, dtype=torch.bool, device=history.device)]
        sales_input = torch.cat([history, observed.unsqueeze(-1).float()], dim=-1)
        tokens.append(self.position(self.sales_proj(sales_input)) + type_weight[TOKEN_TYPES['sales']])
        ignore.append(~observed)
        tokens.append((self.context_proj(context) + type_weight[TOKEN_TYPES['context']]).unsqueeze(1))
        ignore.append(torch.zeros(batch, 1, dtype=torch.bool, device=history.device))
        present = present or {}
        if self.use_meta:
            token = sum(embedding(meta[:, i]) for i, embedding in enumerate(self.meta_embeddings))
            tokens.append((self.meta_norm(token) + type_weight[TOKEN_TYPES['meta']]).unsqueeze(1))
            ignore.append((~self._flag(present, 'meta', batch, history.device)).unsqueeze(1))
        if self.use_image:
            tokens.append((self.image_proj(self.image_norm(image)) + type_weight[TOKEN_TYPES['image']]).unsqueeze(1))
            ignore.append((~self._flag(present, 'image', batch, history.device)).unsqueeze(1))
        if self.use_text:
            tokens.append((self.text_proj(self.text_norm(text)) + type_weight[TOKEN_TYPES['text']]).unsqueeze(1))
            ignore.append((~self._flag(present, 'text', batch, history.device)).unsqueeze(1))
        encoded = self.encoder(torch.cat(tokens, dim=1), src_key_padding_mask=torch.cat(ignore, dim=1))
        return self.head(encoded[:, 0])

    @staticmethod
    def _flag(present, name, batch, device):
        flag = present.get(name)
        return torch.ones(batch, dtype=torch.bool, device=device) if flag is None else flag
