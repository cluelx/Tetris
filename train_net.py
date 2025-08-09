# 神经网络训练

from tetris_own import *
from dqn_agent_own import *
import copy  
from test import test

def choose_best_state(agent,states,epsilon=0.1):
    '''Returns the best state for a given collection of states'''
    # max_value = None
    best_state = None

    if random.random() <= epsilon:
        return random.choice(list(states))
    else:
        q_temp = np.empty((0,))

        for state in states:
            
            # print(state)
            input_data = [state[0],state[1],state[2],state[3]]
            input_data = np.array(input_data)
            input_tensor = torch.tensor(input_data,dtype=torch.float32)
            # 获取神经网络计算出的值
            value = agent(input_tensor)
            # value = agent(input_tensor).detach().numpy()
            value = value.item()
            q_temp= np.append(q_temp,value)

    best_state = list(states)[np.argmax(q_temp)]
    # print(best_state)
    return best_state


def Q_learning():
    max_steps= 1000000
    epsilon = 0.1
    env = Tetris()
    scores = []
    epoch = 2000

    # 存储游戏数据
    current_state_list = []
    next_states_list = []
    reward_list = [] 
    done_list = []
    for i in range(epoch):
        # batch_size = 32
        batch_size = 512
        
        
        done = False
        steps = 0
        max_steps = None
        current_state = env.reset()
        while not done and (not max_steps or steps < max_steps):
            next_states = env.get_next_states()
            # cur_state = env._get_board_props(env.board)
            # print(len(next_states))
            # if len(next_states) == 0:
            #     q_value[cur_state[0],cur_state[1],cur_state[2],cur_state[3]] = reward
            #     break

            best_state = choose_best_state(agent,next_states.values(),epsilon)
            
            best_action = None
            for action, state in next_states.items():
                if state == best_state:
                    best_action = action
                    break
           

               
            # print(q_temp)
            # if len(q_temp) >0:
            #     best_action = actions[np.argmax(q_temp)]
            #     ne_state = sts[np.argmax(q_temp)]
            # print(best_action)
            

           
            reward, done = env.play(best_action[0], best_action[1])


            current_state_list.append(current_state)
            # print(current_state)
            
            next_states_list.append(next_states[best_action])
            # print(next_states[best_action])
            reward_list.append(reward)
            # 为了后面的计算
            if done==True:

                done_list.append(1)
            else:
                done_list.append(0)

            current_state = next_states[best_action]
            # print(np.array(env.board))
            # sleep(4)
            steps += 1

        # tarin
        # print(current_state_list)
        # if 1==1:
        if len(current_state_list)>5000:
            print("__________________train")
            dataset = Mydataset(np.array(current_state_list),np.array(next_states_list),np.array(reward_list),np.array(done_list))
            
            train_loader = DataLoader(dataset,batch_size=batch_size,shuffle=True)
            # 拷贝模型
            agent2 =copy.deepcopy(agent)
            for items in train_loader:                
                c_states,n_states,rewards,dones = items
                c_states = c_states.to(torch.float32)
                # print(c_states.shape)[32, 4]
                n_states = n_states.to(torch.float32)
                # print(n_states.shape)[32, 4]
                rewards =rewards.to(torch.float32)
                # print(rewards.shape)[32]
                dones = dones.to(torch.float32)


                # print(c_states[0][0])
                
                values = torch.squeeze(agent(c_states))
               


                # 减少维度
                new_values = torch.squeeze(agent2(n_states))
                # new_values = torch.squeeze(agent(n_states))
                targets = rewards + torch.mul(new_values,(1 - dones))*0.95
                # print(targets.shape)
                # if i == 0:
                #     print("value",values)
                #     print("target",targets)
                #     i = 1
                # else:
                #     targets = rewards
                # print(targets.shape)[32, 1]
                # print(values.shape)[32]
                # targets = targets.squeeze(-1)  # 移除目标张量的第二维（如果它是单列的）
                # values =values.
                loss = loss_fn(targets,values)
                loss.backward()
                optimizer.step()
        

            # if epsilon>0:
            #     epsilon -= 1/2000                

        s = env.get_game_score()
        scores.append(s)
        # if s>10:
        if s>1000:
            # 进行测试（可选？)
            agent.eval()
            print("__________test")
            with torch.no_grad():
                res = test(agent=agent,epoch=5,show=False)
                if np.average(res) > 10000:
                    torch.save(agent,"net"+str(i)+"_"+str(s)+".pth")


            # print("win")
            # torch.save(agent,"net"+str(i)+"_"+str(s)+".pth")
        if i%100 == 0:

            print(i,env.get_game_score())
            print(np.average(scores))
    print(scores)


# agent = DQNAgent(4,[32,32],['relu','relu'])
agent = DQNAgent()
optimizer = torch.optim.Adam(agent.parameters(), lr=2e-4)

loss_fn = nn.MSELoss()
agent.train()  
Q_learning()