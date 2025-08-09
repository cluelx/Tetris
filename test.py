from tetris_own import *
from dqn_agent_own import *



def choose_best_state(agent,states,epsilon=0.1):
    '''Returns the best state for a given collection of states'''
    # max_value = None
    best_state = None

    if random.random() <= epsilon:
        return random.choice(list(states))
    else:
        # for state in states:
        #     value = self.predict_value(np.reshape(state, [1, self.state_size]))
        #     if not max_value or value > max_value:
        #         max_value = value
        #         best_state = state

        q_temp = np.empty((0,))
        # print(len(states))

        for state in states:
 
            input_data = [state[0],state[1],state[2],state[3]]
            input_data = np.array(input_data)
            input_tensor = torch.tensor(input_data,dtype=torch.float32)
            value = agent(input_tensor)
            value = value.item()
            q_temp= np.append(q_temp,value)
            # actions.append(action)
            # sts.append(state)
    # print(q_temp)

    best_state = list(states)[np.argmax(q_temp)]
    # print(best_state)
    return best_state



    

# 默认测试一轮，不显示board(show=False) 返回得分
def test(agent,epoch=1,show=False):
    epsilon = 0
    env = Tetris()
    scores = []
    rows = []

    # 标记平均成绩的起始点
    flag = 0

   
    for i in range(epoch):
        
        done = False
        steps = 0
        max_steps = None
        while not done and (not max_steps or steps < max_steps):
            next_states = env.get_next_states()
    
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


            if show==True:
                print(np.array(env.board))
                sleep(4)
            steps += 1

      
        s = env.get_game_score()
        print("消除的总行数:",(s-steps)/10)
        scores.append(s)
        rows.append((s-steps)/10)
        
     
        if i%10 == 0:
            print(i,env.get_game_score())
            print(np.average(scores[flag:]))
            flag-=10
        flag+=1
    print(scores)
    print(rows)

    return scores




if __name__ == "__main__":
    agent = torch.load("net748_777.pth")
    # max:15122.0rows 6000rows 5369rows  [2547.0, 2986.9, 2987.0, 2987.1, 2987.2]
    # agent = torch.load("net6835.pth")
    # max:1152 1158.0

    test(agent,1,show=True)
