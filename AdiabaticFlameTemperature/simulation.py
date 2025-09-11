import cantera as ct
import numpy as np

def adiabatic_flame_temperature(
        pressure: float,
        temperature: float,
        oxidizer: dict,
        fuel: dict, 
        sim_precision = 50
        is_air = True,
        phi_air = 1.08
):
    """
        Documentation
    """

    ######## Setup Cantera ########
    # Phases
    fuel_phases = []
    for ph in fuel.keys():
        fuel_phases.append(
            ct.Solution(fuel[ph][1].value())
        )
        fuel_phases[-1].X = fuel[ph][0]
    
    oxidizer_phases = []
    for ph in oxidizer.keys():
        oxidizer_phases.append(
            ct.Solution(oxidizer[ph][1].value())
        )
        oxidizer_phases[-1].X = fuel[ph][0]



    gas = ct.Solution('gri30.yaml')     # Fase gasosa
    carvao = ct.Solution('Hashemi.yaml')   # Fase sólida

    # Composição das fases da mistura
    gas.X  = gas_str + ',' + ar_str
    carvao.X = carvao_str

    # Aplicação do equivalence ratio na fase gasosa
    gas.set_equivalence_ratio(
        phi = phi_air,
        fuel = gas_str, 
        oxidizer = ar_str,
        basis = 'mole'
    )
    carvao.set_equivalence_ratio(
        phi = phi_air,
        fuel = carvao_str, 
        oxidizer = ar_str,
        basis = 'mole'
    )

    # Mistura das fases
    mix_fases = [(gas, fH2 + phi_air), (carvao, fcoal)]
    mix = ct.Mixture(mix_fases)

    # Arrays para armazenamento de dados
    tad = np.zeros(npoints)
    xeq = np.zeros((mix.n_species, npoints))
   
    ######## Simulação ########
    max_T = 0
    for i in range(npoints):
        gas.set_equivalence_ratio(
            phi_air, 
            gas_str, 
            ar_str
        )
        carvao.set_equivalence_ratio(
            phi_air, 
            carvao_str, 
            ar_str
        )
        mix = ct.Mixture(mix_fases)
        mix.T, mix.P = T0, p

        mix.equilibrate('HP', solver='auto', max_steps=5000)

        tad[i] = mix.T
        xeq[:, i] = mix.species_moles


    return tad.max()