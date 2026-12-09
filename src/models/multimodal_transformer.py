"""Token-level fusion for observed retail sales and static product modalities."""
import torch
from torch import nn

from src.models.sales_transformer import PositionalEncoding


class MultimodalSalesTransformer(nn.Module):
    MODALITIES = {
        'sales': (False, False),
        'sales_image': (True, False),
        'sales_text': (False, True),
        'full': (True, True),
    }

    def __init__(self, seq_len=12, pred_len=2, image_dim=768, text_dim=384,
                 d_model=64, nhead=4, num_layers=2, dim_feedforward=128,
                 dropout=0.1, modalities='full', missing_strategy='zero'):
        super().__init__()
        if modalities not in self.MODALITIES:
            raise ValueError(f'Unknown modality configuration: {modalities}')
        if seq_len < 1 or pred_len < 1 or image_dim < 1 or text_dim < 1:
            raise ValueError('Sequence, prediction and embedding dimensions must be positive')
        if d_model % nhead:
            raise ValueError('d_model must be divisible by nhead')
        self.seq_len, self.pred_len = seq_len, pred_len
        self.image_dim, self.text_dim = image_dim, text_dim
        self.modalities = modalities
        if missing_strategy not in {'zero', 'learned'}:
            raise ValueError('missing_strategy must be zero or learned')
        self.missing_strategy = missing_strategy
        self.use_image, self.use_text = self.MODALITIES[modalities]
        self.sales_proj = nn.Linear(1, d_model)
        self.image_proj = nn.Linear(image_dim, d_model) if self.use_image else None
        self.text_proj = nn.Linear(text_dim, d_model) if self.use_text else None
        self.position = PositionalEncoding(d_model, max_len=seq_len)
        self.type_embedding = nn.Embedding(4, d_model)  # CLS, sales, image, text
        self.cls_token = nn.Parameter(torch.zeros(1, 1, d_model))
        if missing_strategy == 'learned':
            self.image_mask_token = nn.Parameter(torch.zeros(d_model))
            self.text_mask_token = nn.Parameter(torch.zeros(d_model))
            self.history_mask_token = nn.Parameter(torch.zeros(d_model))
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model, nhead=nhead, dim_feedforward=dim_feedforward,
            dropout=dropout, batch_first=True,
        )
        self.encoder = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        self.head = nn.Sequential(nn.Linear(d_model, 32), nn.ReLU(),
                                  nn.Dropout(dropout), nn.Linear(32, pred_len))

    def forward(self, history, image_emb=None, text_emb=None,
                image_available=None, text_available=None, history_mask=None, **kwargs):
        if history.ndim != 3 or history.shape[1:] != (self.seq_len, 1):
            raise ValueError(f'history must have shape (batch, {self.seq_len}, 1)')
        batch = history.shape[0]
        cls = self.cls_token.expand(batch, -1, -1) + self.type_embedding.weight[0]
        sales = self.position(self.sales_proj(history)) + self.type_embedding.weight[1]
        if self.missing_strategy == 'learned' and history_mask is not None:
            missing = ~torch.as_tensor(history_mask, device=history.device).bool().squeeze(-1)
            sales = torch.where(missing.unsqueeze(-1),
                                self.history_mask_token.view(1, 1, -1) + self.type_embedding.weight[1], sales)
        tokens = [cls, sales]
        if self.use_image:
            if image_emb is None or image_emb.shape != (batch, self.image_dim):
                raise ValueError(f'image_emb must have shape (batch, {self.image_dim})')
            if image_available is not None:
                image_emb = image_emb * torch.as_tensor(image_available, device=image_emb.device).reshape(-1, 1)
            image_token = self.image_proj(image_emb)
            if self.missing_strategy == 'learned' and image_available is not None:
                image_token = torch.where(~torch.as_tensor(image_available, device=image_emb.device).bool().reshape(-1, 1),
                                          self.image_mask_token.view(1, -1), image_token)
            tokens.append(image_token.unsqueeze(1) + self.type_embedding.weight[2])
        if self.use_text:
            if text_emb is None or text_emb.shape != (batch, self.text_dim):
                raise ValueError(f'text_emb must have shape (batch, {self.text_dim})')
            if text_available is not None:
                text_emb = text_emb * torch.as_tensor(text_available, device=text_emb.device).reshape(-1, 1)
            text_token = self.text_proj(text_emb)
            if self.missing_strategy == 'learned' and text_available is not None:
                text_token = torch.where(~torch.as_tensor(text_available, device=text_emb.device).bool().reshape(-1, 1),
                                         self.text_mask_token.view(1, -1), text_token)
            tokens.append(text_token.unsqueeze(1) + self.type_embedding.weight[3])
        return self.head(self.encoder(torch.cat(tokens, dim=1))[:, 0])
