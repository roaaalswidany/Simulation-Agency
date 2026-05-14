import numpy as np

from scipy.integrate import odeint

import pandas as pd

def sir_model(y, t, N, beta, gamma):
    
    S, I, R = y
    
    dSdt = -beta * S * I / N
    
    dIdt = beta * S * I / N - gamma * I
    
    dRdt = gamma * I
    
    return [dSdt, dIdt, dRdt]

def run_simulation(N, I0, R0, beta, gamma, days=160):
    
    S0 = N - I0 - R0
    
    y0 = [S0, I0, R0]
    
    t = np.linspace(0, days, days)
    
    ret = odeint(sir_model, y0, t, args=(N, beta, gamma))
    
    df = pd.DataFrame(ret, columns=['susceptible', 'infected', 'recovered'])
    
    df['day'] = t
    
    return df