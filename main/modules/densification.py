"""
    ==================================================================

                          DRY DENSIFICATION MODULE

        This module calculates the dry densification of the model's
        subsurface snow & firn layers during a single model timestep.

    ==================================================================
"""

import numpy as np
from constants import *
from parameters import *
from numba import njit

# ================= #
# Dry Densification
# ================= #

def densification(GRID,dt,accumulation):
    """ This module calculates the dry densification of the snowpack """

    # ========================= #
    # Snow & Firn Densification
    # ========================= #

    snow_firn_densification_allowed = ['Anderson76', 'Ligtenberg11', 'hybrid', 'disabled']
    if snow_firn_densification_method == 'Anderson76':
        method_Anderson(GRID,dt)
    elif snow_firn_densification_method == 'Ligtenberg11':
        method_Ligtenberg(GRID,dt,accumulation)
    elif snow_firn_densification_method == 'hybrid':
        method_hybrid(GRID,dt,accumulation)
    elif snow_firn_densification_method == 'disabled':
        pass
    else:
        raise ValueError("Snow & firn densification method = \"{:s}\" is not allowed, must be one of {:s}".format(snow_firn_densification_method, ", ".join(snow_firn_densification_allowed)))

    # ================= #
    # Ice Densification
    # ================= #

    ice_densification_allowed = ['Wilkinson88','disabled']
    if ice_densification_method == 'Wilkinson88':
        method_Wilkinson(GRID,dt)
    elif ice_densification_method == 'disabled':
        pass
    else:
        raise ValueError("Ice densification method = \"{:s}\" is not allowed, must be one of {:s}".format(ice_densification_method, ", ".join(ice_densification_allowed)))    

# ====================================================================================================================

# ==================== #
# Anderson 1976 Method
# ==================== #

@njit
def method_Anderson(GRID,dt):
    """ Densification based on overburden pressure and snow thermal metamorphosis
        after Anderson (1976)

        Parameters:
                    dt                                  ::    Integration time in a model time-step [s]
                    snow_settling_rate_coeff            ::    Snow settling rate coefficient [s-1]
                    snow_settling_density_threshold     ::    Snow settling density threshold [kg m-3]
                    snow_viscosity_temperature_coeff    ::    Snow viscosity temperature coefficient [K-1]
                    snow_viscosity_density_coeff        ::    Snow viscosity density coefficient [m3 kg-1]
                    base_snow_viscosity                 ::    Base snow viscosity [Pa s]
        Input: 
                    GRID             ::    Subsurface GRID variables -->
                    rho (z)          ::    Layer density [kg m-3]
                    h (z)            ::    Layer height [m]
                    T (z)            ::    Layer temperature [K]
                    icf (z)          ::    Layer ice fraction [-]
        Output:
                    rho (z)          ::    Layer density (updated) [kg m-3]

    """

    # Extract variables:
    rho = np.array(GRID.get_density())
    h   = np.array(GRID.get_height())
    T   = np.array(GRID.get_temperature())
    icf = np.array(GRID.get_ice_fraction())

    # Overburden nodal snow mass (subtract half of layer height to get nodal centre):
    M_s = np.cumsum(rho * h) - (0.5 * h * rho)

    # Viscosity
    eta = base_snow_viscosity * np.exp(snow_viscosity_temperature_coeff * (zero_temperature - T) + snow_viscosity_density_coeff * rho) 

    # Binary mask for snow/ice determination:
    mask = np.where(rho < snow_ice_threshold,1,0)

    # Layer density change:
    drho = mask * (((M_s * g) / eta) + snow_settling_rate_coeff * np.exp(-0.042 * (zero_temperature - T) - 0.046 * np.maximum(0.0, rho - snow_settling_density_threshold))) * dt * rho

    # Calculate change in volumetric ice fraction:
    dicf = np.maximum(0.0, drho / ice_density)

    # Set updated volumetric ice fraction:
    GRID.set_ice_fraction(np.minimum(1, icf + dicf))

    # Set updated layer height due to compaction:
    GRID.set_height(np.maximum(minimum_snow_layer_height, h * (rho / (rho + drho))))

# ====================================================================================================================

# ================================================================= #
# Arthern et al., 2010 (modified by Ligtenberg et al., 2011) Method
# ================================================================= #

@njit
def method_Ligtenberg(GRID,dt,accumulation):
    """ Densification based on in situ measurements of Antarctic snow compaction
        after Arthern et al. 2010 (modified by Ligtenberg et al. 2011)

        Parameters:
                    dt                                  ::    Integration time in a model time-step [s]
                    MO550_intercept_regression_coeff    ::    MO intercept regression coefficient for densities < 550 kg m-3 [-]
                    MO550_gradient_regression_coeff     ::    MO gradient  regression coefficient for densities < 550 kg m-3 [-]
                    MO830_intercept_regression_coeff    ::    MO intercept regression coefficient for densities > 550 kg m-3 [-]
                    MO830_gradient_regression_coeff     ::    MO gradient  regression coefficient for densities > 550 kg m-3 [-]  
        Input:
                    GRID             ::    Subsurface GRID variables -->
                    rho (z)          ::    Layer density [kg m-3]
                    h (z)            ::    Layer height [m]
                    T (z)            ::    Layer temperature [K]
                    T avg (z)        ::    Average layer temperature (EMA) [K]
                    icf (z)          ::    Layer ice fraction [-]
                    accumulation     ::    Grid annual accumulation [m a-1]
        Output:
                    rho (z)          ::    Layer density (updated) [kg m-3]
    """

    # Extract variables:
    rho = np.asarray(GRID.get_density())
    h   = np.asarray(GRID.get_height())
    T   = np.asarray(GRID.get_temperature())
    T_avg = np.asarray(GRID.get_average_temperature())
    icf = np.asarray(GRID.get_ice_fraction())

    # Convert units:
    b = max(accumulation * 1000, 1) # accumulation [mm w.e. a-1]
    dt_frac = dt / (365 * 24 * 3600) # timestep as a fraction of a calendar year

    # Binary mask for snow/ice determination:
    mask = np.where(rho < snow_ice_threshold,1,0)

    # Modelled-Observed (MO) dimensionless tuning ratio:
    MO550 = 0.07 * np.maximum(MO550_intercept_regression_coeff - MO550_gradient_regression_coeff * np.log(b) , 0.25)
    MO830 = 0.03 * np.maximum(MO830_intercept_regression_coeff - MO830_gradient_regression_coeff * np.log(b) , 0.25)
    MO = np.where(rho < 550, MO550 , MO830)

    # Estimate average temperature using an Exponential Moving Average (EMA):  
    alpha = (2 * dt_frac) / (5 + dt_frac) # smoothing factor (five-yearly average)
    T_avg = (T * alpha) + (T_avg * (1 - alpha))
    GRID.set_average_temperature(T_avg)

    # Layer density change:
    drho = mask * dt_frac * MO * b * g * (ice_density - rho) * np.exp((-Ec / (R * T)) + (Eg / (R * T_avg)))

    # Calculate change in volumetric ice fraction:
    dicf = np.maximum(0.0, drho / ice_density)

    # Set updated volumetric ice fraction:
    GRID.set_ice_fraction(np.minimum(1, icf + dicf))

    # Set updated layer height due to compaction:
    GRID.set_height(np.maximum(minimum_snow_layer_height, h * (rho / (rho + drho))))

# ====================================================================================================================

# ============= #
# Hybrid Method
# ============= #

@njit
def method_hybrid(GRID,dt,accumulation):
    """ Hybrid densification method using the Anderson (1976) scheme for snow and
        the Arthern et al. 2010 (enhanced by Ligtenberg et al. 2011) scheme for denser firn

        Parameters:
                    dt                                  ::    Integration time in a model time-step [s]
                    snow_settling_rate_coeff            ::    Snow settling rate coefficient [s-1]
                    snow_settling_density_threshold     ::    Snow settling density threshold [kg m-3]
                    snow_viscosity_temperature_coeff    ::    Snow viscosity temperature coefficient [K-1]
                    snow_viscosity_density_coeff        ::    Snow viscosity density coefficient [m3 kg-1]
                    base_snow_viscosity                 ::    Base snow viscosity [Pa s]
                    MO830_intercept_regression_coeff    ::    MO intercept regression coefficient for densities > 550 kg m-3 [-]
                    MO830_gradient_regression_coeff     ::    MO gradient  regression coefficient for densities > 550 kg m-3 [-]
                    densification_transition_min        ::    Densification minimum threshold for scheme transition [kg m-3]
                    densification_transition_min        ::    Densification maximum threshold for scheme transition [kg m-3]
                    
        Input:
                    GRID             ::    Subsurface GRID variables -->
                    rho (z)          ::    Layer density [kg m-3]
                    h (z)            ::    Layer height [m]
                    T (z)            ::    Layer temperature [K]
                    T avg (z)        ::    Average layer temperature (EMA) [K]
                    icf (z)          ::    Layer ice fraction [-]
                    accumulation     ::    Grid annual accumulation [m a-1]
        Output:
                    rho (z)          ::    Layer density (updated) [kg m-3]
    """

    # Extract variables:
    rho = np.asarray(GRID.get_density())
    h   = np.asarray(GRID.get_height())
    T   = np.asarray(GRID.get_temperature())
    T_avg = np.asarray(GRID.get_average_temperature())
    icf = np.asarray(GRID.get_ice_fraction())

    # Convert units:
    b = max(accumulation * 1000, 1) # accumulation [mm w.e. a-1]
    dt_frac = dt / (365 * 24 * 3600) # timestep as a fraction of a calendar year

    # Binary mask for snow/ice determination:
    mask = np.where(rho < snow_ice_threshold,1,0)

    # Overburden nodal snow mass (subtract half of layer height to get nodal centre):
    M_s = np.cumsum(rho * h) - (0.5 * h * rho)

    # Viscosity
    eta = base_snow_viscosity * np.exp(snow_viscosity_temperature_coeff * (zero_temperature - T) + snow_viscosity_density_coeff * rho)

    # Estimate average temperature using an Exponential Moving Average (EMA):  
    alpha = (2 * dt_frac) / (5 + dt_frac) # smoothing factor (five-yearly average)
    T_avg = (T * alpha) + (T_avg * (1 - alpha))
    GRID.set_average_temperature(T_avg)

    # Modelled-Observed (MO) dimensionless tuning ratio:
    MO830 = 0.03 * np.maximum(MO830_intercept_regression_coeff - MO830_gradient_regression_coeff * np.log(b) , 0.25)

    # Snow densification (Anderson, 1976)
    drho_snow = (((M_s * g) / eta) + snow_settling_rate_coeff * np.exp(-0.042 * (zero_temperature - T) - 0.046 * np.maximum(0.0, rho - snow_settling_density_threshold))) * dt * rho 
    
    # Firn densification (Ligtenberg et al., 2011)
    drho_firn = dt_frac * MO830 * b * g * (ice_density - rho) * np.exp((-Ec / (R * T)) + (Eg / (R * T_avg))) 

    # Snow-firn transition densification:
    w = (rho - densification_transition_min) / (densification_transition_max - densification_transition_min)
    drho_trans = (1 - w) * drho_snow + w * drho_firn

    # Hybrid scheme density change:
    drho = mask * np.where(rho <  densification_transition_min, drho_snow,
                  np.where(rho <= densification_transition_max, drho_trans, drho_firn))

    # Calculate change in volumetric ice fraction:
    dicf = np.maximum(0.0, drho / ice_density)

    # Set updated volumetric ice fraction:
    GRID.set_ice_fraction(np.minimum(1, icf + dicf))

    # Set updated layer height due to compaction:
    GRID.set_height(np.maximum(minimum_snow_layer_height, h * (rho / (rho + drho))))
    
# ====================================================================================================================

# ===================== #
# Wilkinson 1988 Method
# ===================== #

@njit
def method_Wilkinson(GRID,dt):

    """ Densification beyond the pore closure threshold
        after Wilkinson 1988

        Parameters:
                    dt               ::    Integration time in a model time-step [s]
        Input:
                    GRID             ::    Subsurface GRID variables -->
                    rho (z)          ::    Layer density [kg m-3]
                    h (z)            ::    Layer height [m]
                    T (z)            ::    Layer temperature [K]
                    icf (z)          ::    Layer ice fraction [-]
                    phi (z)          ::    Layer porosity [-]
        Output:
                    rho (z)          ::    Layer density (updated) [kg m-3]
    """

    # Extract variables:
    rho = np.array(GRID.get_density())
    h   = np.array(GRID.get_height())
    T   = np.asarray(GRID.get_temperature())
    icf = np.array(GRID.get_ice_fraction())
    phi = np.array(GRID.get_porosity())

    # Overburden nodal snow/firn pressure (subtract half of layer height to get nodal centre):
    P_overburden = (np.cumsum(rho * h) - (0.5 * h * rho)) * g

    # Binary mask for snow/ice determination:
    mask = np.where(rho >= snow_ice_threshold,1,0)

    # Porosity threshold at pore closure: 
    phi_threshold = 1.0 - (snow_ice_threshold / ice_density)

    # Internal pore / bubble pressure (Ideal gas law) [Pa]:
    P_pore = np.where(phi > phi_threshold, Atm_Pressure, Atm_Pressure * (phi_threshold / np.maximum(phi, 1e-5)))

    # Effective overburden pressure [Pa]: 
    P = np.maximum(P_overburden - P_pore, 0)

    # Layer porosity change (according to Maeno & Ebinuma, 1983)
    dphi = mask * dt * - (3 / 2 ) * 1.0e-15 * np.exp(-Ec / (R * T)) * (1.0 - phi) * ((3 / (2 * 3)) * P / (1.0 - phi **(1.0 / 3)))** 3

    # Calculate change in volumetric ice fraction:
    dicf = np.maximum(0.0, -dphi)

    # Set updated volumetric ice fraction:
    GRID.set_ice_fraction(np.minimum(1, icf + dicf))

    # Set updated layer height due to compaction:
    GRID.set_height(np.maximum(minimum_snow_layer_height, h * (icf / (icf + dicf))))

# ====================================================================================================================
