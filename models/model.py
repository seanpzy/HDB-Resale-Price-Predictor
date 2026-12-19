import torch
from torch import nn

class PricePredictorV2(nn.Module):
    def __init__(self):
        super().__init__()
        self.layer_1 = nn.Sequential(
            nn.Linear(in_features = 53, out_features = 16),
            nn.ReLU()
        )

        self.layer_2 = nn.Sequential(
            nn.Linear(in_features = 16, out_features = 16),
            nn.ReLU()
        )

        self.layer_3 = nn.Sequential(
            nn.Linear(in_features = 16, out_features = 16),
            nn.ReLU()
        )

        self.layer_4 = nn.Sequential(
            nn.Linear(in_features = 16, out_features = 16),
            nn.ReLU(),
            nn.Dropout(p = 0.5)    
        )

        self.layer_5 = nn.Sequential(
            nn.Linear(in_features = 16, out_features = 1)
        )


    def forward(self, x):
        return self.layer_5(self.layer_4(self.layer_3(self.layer_2(self.layer_1(x)))))
