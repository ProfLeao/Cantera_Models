import cantera as ct
import numpy as np
import matplotlib.pyplot as plt

def simulacao(fH2, fcoal, phi_ar=1.08):
    ######## Setup de parâmetros básicos ########
    p = ct.one_atm  # Pressão
    T0 = 1473.15    # Temperatura dos gases
    npoints = 50     # Número de pontos de precisão

    # Composições de referência
    ar_str = 'O2:1.0, N2:3.76'
    gas_str = f"H2:{fH2}"
    carvao_str = f"CHAR:{fcoal}" # Fase sólida

    ######## Setup Cantera ########
    # Fases da mistura
    gas = ct.Solution('gri30.yaml')     # Fase gasosa
    carvao = ct.Solution('Hashemi.yaml')   # Fase sólida

    # Composição das fases da mistura
    gas.X  = gas_str + ',' + ar_str
    carvao.X = carvao_str

    # Aplicação do equivalence ratio na fase gasosa
    gas.set_equivalence_ratio(
        phi = phi_ar,
        fuel = gas_str, 
        oxidizer = ar_str,
        basis = 'mole'
    )
    carvao.set_equivalence_ratio(
        phi = phi_ar,
        fuel = carvao_str, 
        oxidizer = ar_str,
        basis = 'mole'
    )

    # Mistura das fases
    mix_fases = [(gas, fH2 + phi_ar), (carvao, fcoal)]
    mix = ct.Mixture(mix_fases)

    # Arrays para armazenamento de dados
    tad = np.zeros(npoints)
    xeq = np.zeros((mix.n_species, npoints))
   
    ######## Simulação ########
    max_T = 0
    for i in range(npoints):
        gas.set_equivalence_ratio(
            phi_ar, 
            gas_str, 
            ar_str
        )
        carvao.set_equivalence_ratio(
            phi_ar, 
            carvao_str, 
            ar_str
        )
        mix = ct.Mixture(mix_fases)
        mix.T, mix.P = T0, p

        mix.equilibrate('HP', solver='auto', max_steps=5000)

        tad[i] = mix.T
        xeq[:, i] = mix.species_moles


    return tad.max()

def main():

    pH2 = range(5,25,5) # Percentual 5 a 20% com step de 5%
    fH2 = [ 0.07834, 0.09902, 0.12101, 0.14225]
    fcoal = [0.11537, 0.10635, 0.10034, 0.09290]

    for i,p in enumerate(pH2):
        T_adiabatica = simulacao(
            fH2 = fH2[i],
            fcoal = fcoal[i],
            phi_ar= 1.08 
        )
        print(f"Para uma concetração de {p}%" +\
              f" de H2 a Temperatura Adiabática foi de {T_adiabatica:.4f} K")

if __name__ == "__main__":
    main()


