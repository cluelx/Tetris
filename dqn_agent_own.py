# 神经网络模型
import torch  
import torch.nn as nn  
import torch.nn.functional as F  
import random  
from torch.utils.data import Dataset, DataLoader
import torch.nn.init as init

class DQNAgent(nn.Module): 
     
    def __init__(self, state_size=4, n_neurons = [32,32], activations = ['relu','relu','relu']):  
        super(DQNAgent, self).__init__() 
    #     self.out = nn.Sequential(
    #         nn.Linear(state_size,n_neurons[0]),
    #         self.get_activation(activations[0]),
    #         nn.Linear(n_neurons[0],n_neurons[1]),
    #         self.get_activation(activations[1]),
    #         nn.Linear(n_neurons[1],1),
    #         self.get_activation(activations[2])
    #     )
    #      # 应用He初始化 (适用于relu的初始化) 
    #     self.apply(self.initialize_weights)  
  
    # def initialize_weights(self, m):  
    #     if isinstance(m, nn.Linear):  
    #         init.kaiming_normal_(m.weight, mode='fan_in', nonlinearity='relu')  
    #         if m.bias is not None:  
    #             init.zeros_(m.bias)  
  

         
        self.layers = nn.ModuleList()  
          
        # 输入层  
        self.layers.append(nn.Linear(state_size, n_neurons[0]))  
        self.layers.append(self.get_activation(activations[0]))  
          
        # 隐藏层  
        self.layers.append(nn.Linear(n_neurons[0], n_neurons[1])) 
        self.layers.append(self.get_activation(activations[1]))  
        # for i in range(len(n_neurons)-1):  
        #     self.layers.append(nn.Linear(n_neurons[i-1], n_neurons[i]))  
        #     self.layers.append(get_activation(activations[i]))  
          
        # 输出层，假设输出层没有激活函数  
        self.layers.append(nn.Linear(n_neurons[1], 1))  
          
        # # 损失函数作为类的属性，但不参与模型结构  
        # self.loss_fn = loss_fn  
          
    def forward(self, x):  
        for layer in self.layers:  
            x = layer(x)  
        # print(type(x))
        # x = self.out(x)
        return x  
    
    
    
    
  
# 辅助函数，用于根据字符串激活函数名返回对应的PyTorch激活函数  
    def get_activation(self,activation_name):  
        if activation_name == 'relu':  
            return nn.ReLU()  
        elif activation_name == 'sigmoid':  
            return nn.Sigmoid()  
        elif activation_name == 'tanh':  
            return nn.Tanh()  
        # 可以添加更多激活函数  
        else:  
            raise ValueError(f"Unsupported activation function: {activation_name}")  
  
# # 假设你已经有以下属性  
# state_size = ...  # 输入数据的维度  
# n_neurons = [...]  # 每一层的神经元数量列表  
# activations = [...]  # 每一层的激活函数名列表  
# optimizer = ...  # 优化器，例如 torch.optim.Adam  
# loss_fn = ...  # 损失函数，例如 nn.MSELoss()  
  
# # 创建模型实例  
# model = MyDeepNeuralNetwork(state_size, n_neurons, activations, loss_fn)  
  
# # 定义优化器  
# optimizer = torch.optim.Adam(model.parameters())  
  
# # 现在你可以使用model和optimizer来训练你的PyTorch模型了


class Mydataset(Dataset): 
# 传入数组 
    def __init__(self,current_state, next_state, reward, done):  
        self.current_state = current_state  
        self.next_state = next_state  
        self.reward =reward
        self.done = done
    # def __init__(self,data):
    #     self.data = data
#
  
    def __len__(self):  
        # 返回数据集的大小  
        return len(self.current_state)  
  
    def __getitem__(self, idx):  
        # 根据索引返回单个数据点及其目标值  
        # sample = self.data[idx]  
        # target = self.targets[idx]  
        # return sample
        return (self.current_state[idx], self.next_state[idx], self.reward[idx], self.done[idx])
