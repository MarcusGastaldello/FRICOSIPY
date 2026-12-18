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

    densification_allowed = ['Anderson76', 'Ligtenberg11', 'disabled']
    if dry_densification_method == 'Anderson76':
        method_Anderson(GRID,dt)
    elif dry_densification_method == 'Ligtenberg11':
        method_Ligtenberg(GRID,dt,accumulation)
    elif densification_method == 'disabled':
        pass
    else:
        raise ValueError("Densification method = \"{:s}\" is not allowed, must be one of {:s}".format(dry_densification_method, ", ".join(densification_allowed)))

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
    drho = mask * (((M_s * 9.81) / eta) + snow_settling_rate_coeff * np.exp(-0.042 * (zero_temperature - T) - 0.046 * np.maximum(0.0, rho - snow_settling_density_threshold))) * dt * rho

    # Calculate change in volumetric ice fraction:
    dicf = drho / ice_density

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
    dt_frac = dt / (365 * 24 * 3600) # timestep as a fraction of a calendar year [s]

    # Binary mask for snow/ice determination:
    mask = np.where(rho < snow_ice_threshold,1,0)

    # Gravitational Constant:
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
    dicf = drho / ice_density

    # Set updated volumetric ice fraction:
    GRID.set_ice_fraction(np.minimum(1, icf + dicf))

    # Set updated layer height due to compaction:
    GRID.set_height(h * (rho / (rho + drho)))

# ====================================================================================================================
