import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import mean_absolute_percentage_error
from sklearn.preprocessing import MinMaxScaler

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader

# ===================== 1. 设备选择 =====================
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("运行设备：", device)

# ===================== 2. 自动生成数据（修复freq="H"问题） =====================
def generate_data():
    print("正在自动生成模拟负荷数据...")
    # 把大写的 H 改成小写的 h
    time_seq = pd.date_range(start="2024-01-01", periods=500, freq="h")
    base = 400
    trend = 50 * np.sin(np.linspace(0, 10 * np.pi, 500))
    noise = np.random.randn(500) * 8
    load = base + trend + noise

    df = pd.DataFrame({"时间": time_seq, "负荷": load})
    df.to_csv("data.csv", index=False, encoding="gbk")
    return df

# ===================== 3. 数据集 =====================
class MyDataset(Dataset):
    def __init__(self, data):
        self.data = data
    def __getitem__(self, idx):
        return self.data[idx]
    def __len__(self):
        return len(self.data)

def make_loader(df, seq_len=24, batch_size=16):
    values = df["负荷"].values.reshape(-1, 1)
    scaler = MinMaxScaler()
    values = scaler.fit_transform(values)

    seq_data = []
    for i in range(len(values) - seq_len):
        x = values[i:i+seq_len]
        y = values[i+seq_len]
        seq_data.append((torch.FloatTensor(x), torch.FloatTensor(y)))

    loader = DataLoader(MyDataset(seq_data), batch_size=batch_size, shuffle=True, drop_last=True)
    return loader, scaler

# ===================== 4. LSTM 模型 =====================
class LSTM(nn.Module):
    def __init__(self, input_size=1, hidden_size=32, num_layers=2, output_size=1, batch_size=16):
        super().__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.batch_size = batch_size

        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_size, output_size)

    def forward(self, x):
        h0 = torch.randn(self.num_layers, self.batch_size, self.hidden_size).to(device)
        c0 = torch.randn(self.num_layers, self.batch_size, self.hidden_size).to(device)

        out, _ = self.lstm(x, (h0, c0))
        out = self.fc(out[:, -1, :])
        return out

# ===================== 5. 训练 =====================
def train(model, loader, epochs=20):
    criterion = nn.MSELoss()
    opt = torch.optim.Adam(model.parameters(), lr=0.001)
    model.train()

    for epoch in range(epochs):
        total = 0
        for x, y in loader:
            x, y = x.to(device), y.to(device)
            opt.zero_grad()
            pred = model(x)
            loss = criterion(pred, y)
            loss.backward()
            opt.step()
            total += loss.item()

        print(f"Epoch {epoch+1:2d} | Loss: {total/len(loader):.5f}")
    return model

# ===================== 6. 测试 & 画图 =====================
def test_plot(model, loader, scaler):
    model.eval()
    preds, trues = [], []

    with torch.no_grad():
        for x, y in loader:
            x = x.to(device)
            p = model(x).cpu().numpy()
            preds.extend(p)
            trues.extend(y.numpy())

    preds = scaler.inverse_transform(np.array(preds).reshape(-1,1)).flatten()
    trues = scaler.inverse_transform(np.array(trues).reshape(-1,1)).flatten()

    mape = mean_absolute_percentage_error(trues, preds)
    print(f"\n✅ 预测完成！MAPE = {mape:.4f}")

    plt.figure(figsize=(12,5))
    plt.plot(trues[:200], label="真实负荷", c="#4285F4")
    plt.plot(preds[:200], label="LSTM预测", c="#FBBC05", linestyle="--")
    plt.title("LSTM电力负荷预测")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.show()

# ===================== 主程序 =====================
if __name__ == "__main__":
    df = generate_data()
    train_loader, scaler = make_loader(df)
    model = LSTM().to(device)
    print("\n开始训练...")
    model = train(model, train_loader)
    print("\n开始预测...")
    test_plot(model, train_loader, scaler)