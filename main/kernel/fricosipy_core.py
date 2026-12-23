"""
    ==================================================================

                            FRICOSIPY CORE FILE

        This file contains the main simulation that is distributed
        to spatial nodes and executes the main temporal loop. All 
        physical processes are initiated from within this code.

    ==================================================================
"""

import numpy as np
import pandas as pd
from numpy import genfromtxt
from datetime import datetime
import datetime as dt
import os
import sys

from constants import *
from parameters import *
from config import *
from main.kernel.io import IOClass
from main.modules.shortwave_radiation import TOA_insolation, shortwave_radiation_input
from main.kernel.init import init_snowpack
from main.modules.albedo import update_albedo
from main.modules.penetrating_radiation import penetrating_radiation
from main.modules.surface_roughness import update_roughness
from main.modules.surface_temperature import update_surface_temperature
from main.modules.percolation_refreezing import percolation_refreezing
from main.modules.thermal_diffusion import thermal_diffusion
from main.modules.densification import densification
from main.modules.snow_metamorphism import snow_metamorphism

# ====================================================================================================================

def fricosipy_core(STATIC, METEO, ILLUMINATION, indY, indX, nt):
    """ The FRICOSIPY core function simulates the model on a single spatial node (x,y):

        Input:
                STATIC                          ::    Xarray dataset containing topographic/static data
                METEO (t)                       ::    Xarray dataset containing meteorological data
                ILLUMINATION (t)                ::    Xarray dataset containing solar illumination data
                indY                            ::    Y spatial index of the simulated node [y]
                indX                            ::    X spatial index of the simulated node [x]
                nt                              ::    Temporal dimension of the output result dataset [t]

        Output:
                indY                            ::    Y spatial index of the simulated node [y]
                indX                            ::    X spatial index of the simulated node [x]

            # Meteorological Variables (6):
                
                AIR_TEMPERATURE (t)             ::    Air temperature [°C]
                AIR_PRESSURE (t)                ::    Air pressure [hPa]
                RELATIVE_HUMIDITY (t)           ::    Relative humidity [%]
                SPECIFIC_HUMIDITY (t)           ::    Specific humidity [g kg-1]
                WIND_SPEED (t)                  ::    Wind speed [m s-1]
                FRACTIONAL_CLOUD_COVER (t)      ::    Fractional cloud cover [-]

            # Surface Energy Fluxes (7):
            
                SHORTWAVE (t)                   ::    Shortwave radiation flux [W m-2]
                LONGWAVE (t)                    ::    Longwave radiation flux [W m-2]
                SENSIBLE (t)                    ::    Sensible heat flux [W m-2]
                LATENT (t)                      ::    Latent heat flux [W m-2]
                SUBSURFACE (t)                  ::    Subsurface heat flux [W m-2] 
                RAIN_HEAT_FLUX (t)              ::    Rain heat flux [W m-2]
                MELT_ENERGY (t)                 ::    Melt energy flux [W m-2]

            # Surface Mass Fluxes (8):

                RAIN (t)                        ::    Rain [m w.e.]
                SNOWFALL (t)                    ::    Snowfall [m w.e.]
                EVAPORATION (t)                 ::    Evaporation [m w.e.]
                SUBLIMATION (t)                 ::    Sublimation [m w.e.]
                CONDENSATION (t)                ::    Condensation [m w.e.]
                DEPOSITION (t)                  ::    Moisture deposition [m w.e.]
                SURFACE_MELT (t)                ::    Surface melt [m w.e.]

            # Subsurface Mass Fluxes (4):

                SURFACE_MASS_BALANCE (t)        ::    Surface mass balance [m w.e.] 
                REFREEZE (t)                    ::    Refreezing [m w.e.]
                SUBSURFACE_MELT (t)             ::    Subsurface melt [m w.e.]
                RUNOFF (t)                      ::    Surface Runoff [m w.e.]
                MASS_BALANCE (t)                ::    Mass balance [m w.e.]

            # Other Information (11):

                SNOW_HEIGHT (t)                 ::    Snow height [m]
                SNOW_WATER_EQUIVALENT (t)       ::    Snow water equivalent [m w.e.]
                TOTAL_HEIGHT (t)                ::    Total height [m]
                SURFACE_ELEVATION (t)           ::    Surface elevation [m a.s.l.]
                SURFACE_TEMPERATURE (t)         ::    Surface temperature [°C]
                SURFACE_HUMIDITY (t)            ::    Surface humidity [g kg-1]
                SURFACE_ALBEDO (t)              ::    Surface albedo [-]
                N_LAYERS (t)                    ::    Number of layers [-]
                FIRN_TEMPERATURE (t)            ::    Firn temperature [°C]
                FIRN_TEMPERATURE_CHANGE (t)     ::    Firn temperature change [°C]
                FIRN_FACIE (t)                  ::    Firn facie [1 : Recrystallization | 2 : Recrystallization-Infiltraion | 3 : Cold-Infilitration | 4 : Temperate]

            Subsurface Variables (12):

                LAYER_DEPTH (z,t)               ::    Layer depth [m]
                LAYER_HEIGHT (z,t)              ::    Layer height [m]
                LAYER_DENSITY (z,t)             ::    Layer density [kg m-3]
                LAYER_TEMPERATURE (z,t)         ::    Layer temperature [°C]
                LAYER_WATER_CONTENT (z,t)       ::    Layer liquid water content [-]
                LAYER_COLD_CONTENT (z,t)        ::    Layer cold content [J m-2]
                LAYER_POROSITY (z,t)            ::    Layer porosity [-]
                LAYER_ICE_FRACTION (z,t)        ::    Layer ice fraction [-]
                LAYER_IRREDUCIBLE_WATER (z,t)   ::    Layer irreducible water content
                LAYER_REFREEZE (z,t)            ::    Layer refreezing [m w.e.]
                LAYER_HYDRO_YEAR (z,t)          ::    Layer hydrological year [yyyy]
                LAYER_GRAIN_SIZE (z,t)          ::    Layer grain size [mm]
  
    """

    # ========================= #
    # GET STATIC DATA FROM FILE
    # ========================= #

    # Required Variables:
    ELEVATION = STATIC.ELEVATION.values
    SLOPE = STATIC.SLOPE.values
    ASPECT = STATIC.ASPECT.values
    LATITUDE = STATIC.LATITUDE.values
    LONGITUDE = STATIC.LONGITUDE.values
    EASTING = STATIC.EASTING.values
    NORTHING = STATIC.NORTHING.values

    # Optional Variables:
    if 'BASAL' in list(STATIC.keys()):
        BASAL = STATIC.BASAL.values
    else:
        BASAL = basal_heat_flux

    # =================== #
    # INITIALISE SNOWPACK
    # =================== #

    GRID = init_snowpack(STATIC)

    # ================================= #
    # GET METEOROLOGICAL DATA FROM FILE
    # ================================= #

    # Interpolate temperature using an air temperature lapse rate
    if 'T2_LAPSE' in list(METEO.keys()):
        T2 = ((METEO.T2.values + zero_temperature) + (ELEVATION - int(METEO.coords['altitude'].item())) * METEO.T2_LAPSE.values) + air_temperature_offset
    else:
        T2 = ((METEO.T2.values + zero_temperature) + (ELEVATION - int(METEO.coords['altitude'].item())) * air_temperature_lapse_rate) + air_temperature_offset

    # Interpolate atmospheric pressure using the barometric equation
    np.seterr(divide = 'ignore') 
    if 'T2_LAPSE' in list(METEO.keys()):
        PRES = np.where(METEO.T2_LAPSE.values == 0,  
                        METEO.PRES.values * np.exp(((-g * M) * (ELEVATION - int(METEO.coords['altitude'].item())))/(R * ((METEO.T2.values + zero_temperature) + air_temperature_offset))),
                        METEO.PRES.values * np.power((T2 / ((METEO.T2.values + zero_temperature) + air_temperature_offset)),((-g * M) / (R * METEO.T2_LAPSE.values))))
    else:
        PRES = METEO.PRES.values * np.power((T2 / ((METEO.T2.values + zero_temperature) + air_temperature_offset)),((-g * M) / (R * air_temperature_lapse_rate)))
    
    # Precipitation:
    precipitation_allowed = ['standard','Mattea21']

    # Standard precipiation data [mm] (Van Pelt et al., 2019)
    if precipitation_method == 'standard':
        if 'RRR' in list(METEO.keys()):
            RRR = METEO.RRR.values * (1 + (ELEVATION - int(METEO.coords['altitude'].item())) * precipitation_lapse_rate) * precipitation_multiplier
        else:
            raise ValueError("Error: Precipitation ('RRR') [mm] must be supplied in the input METEO file")

    # Three-phase precipitation model (Mattea et al., 2021) (Precipitation climatology [m w.e.] * Annual anomaly [-] * Downscaling coefficient) [-]) 
    elif precipitation_method == 'Mattea21':
        if ('PRECIPITATION_CLIMATOLOGY' in list(STATIC.keys())) and ('PRECIPITATION_ANOMALY' in list(METEO.keys())) and ('D' in list(METEO.keys())):
            RRR = STATIC.PRECIPITATION_CLIMATOLOGY.values * METEO.PRECIPITATION_ANOMALY.values * METEO.D.values * precipitation_multiplier
        else:
            raise ValueError("Error: All three variables of the three phase precipitation model ('PRECIPITATION_CLIMATOLOGY', 'PRECIPITATION_ANOMALY','D') must be supplied in the input STATIC & METEO files")

    else:
        raise ValueError("Precipitation method = \"{:s}\" is not allowed, must be one of {:s}".format(precipitation_method, ", ".join(precipitation_allowed)))

    # Remaining variables remain constant across the spatial grid
    RH2 = METEO.RH2.values
    U2 = METEO.U2.values
    MONTH = METEO.time.dt.month.values
    YEAR = METEO.time.dt.year.values
    HYDRO_YEAR = np.where(MONTH < 10, YEAR, YEAR + 1)

    # Radiative fluxes (SWin & LWin):
    if ('SWin' in list(METEO.keys())) and ('LWin' in list(METEO.keys())):
        SWin = METEO.SWin.values
        LWin = METEO.LWin.values
        N = None

    # Input shortwave radiation (SWin) and fractional cloud cover (N):
    elif ('SWin' in list(METEO.keys())) and ('N' in list(METEO.keys())):
        SWin = METEO.SWin.values
        N = METEO.N.values
        LWin = None

    # Input longwave radiation (LWin) and fractional cloud cover (N):
    elif ('LWin' in list(METEO.keys())) and ('N' in list(METEO.keys())):
        SWin = None
        N = METEO.N.values
        LWin = METEO.LWin.values

    # Fractional cloud cover (N) only:
    elif 'N' in list(METEO.keys()):
        N = METEO.N.values
        SWin = None
        LWin = None

    # Radiative fluxes error message:
    else:
        raise ValueError("Error: Either Fractional cloud cover ('N') or incoming Longwave radiation ('LWin') must be supplied in the input METEO file")

    # =============================== #
    # GET ILLUMINATION DATA FROM FILE
    # =============================== #

    ILLUMINATION_NORM = ILLUMINATION.ILLUMINATION_NORM.values # Illumination (Normal Year)
    ILLUMINATION_LEAP = ILLUMINATION.ILLUMINATION_LEAP.values # Illumination (Leap Year)

    # =================== #
    # SHORTWAVE RADIATION
    # =================== #

    # Top of Atmosphere (TOA) Radiation
    DOY = METEO.time.dt.dayofyear.values       # Day of Year
    HOUR = METEO.time.dt.hour.values           # Hour
    LEAP = METEO.time.dt.is_leap_year.values   # Leap Year (Boolean)
    HOY = ((DOY - 1) * 24) + HOUR              # Hour of Year    
    TOA_INSOL, TOA_INSOL_FLAT, TOA_INSOL_NORM = TOA_insolation(LATITUDE, LONGITUDE, SLOPE, ASPECT, HOUR, LEAP, HOY)

    # Illumination
    NODE_ILLUMINATION = np.where(LEAP,ILLUMINATION_LEAP[HOY],ILLUMINATION_NORM[HOY]) 

    # Input Shortwave Radiation
    if ('SWin' in list(METEO.keys())):
        SWin = shortwave_radiation_input(PRES, T2, RH2, TOA_INSOL, TOA_INSOL_FLAT, TOA_INSOL_NORM, NODE_ILLUMINATION, SWin = SWin)
    elif ('N' in list(METEO.keys())):
        SWin = shortwave_radiation_input(PRES, T2, RH2, TOA_INSOL, TOA_INSOL_FLAT, TOA_INSOL_NORM, NODE_ILLUMINATION, N = N)
    
    # ====================== #
    # LOCAL RESULT VARIABLES
    # ====================== #

    # Meteorological Variables (6):
    _AIR_TEMPERATURE = np.full(nt,np.nan, dtype=precision)
    _AIR_PRESSURE = np.full(nt,np.nan, dtype=precision)
    _RELATIVE_HUMIDITY = np.full(nt,np.nan, dtype=precision)
    _SPECIFIC_HUMIDITY = np.full(nt,np.nan, dtype=precision)    
    _WIND_SPEED = np.full(nt,np.nan, dtype=precision)
    _FRACTIONAL_CLOUD_COVER = np.full(nt,np.nan, dtype=precision)

    # Surface Energy Fluxes (7):
    _SHORTWAVE = np.full(nt,np.nan, dtype=precision)
    _LONGWAVE = np.full(nt,np.nan, dtype=precision)
    _SENSIBLE = np.full(nt,np.nan, dtype=precision)
    _LATENT = np.full(nt,np.nan, dtype=precision)
    _SUBSURFACE = np.full(nt,np.nan, dtype=precision)
    _RAIN_HEAT_FLUX = np.full(nt,np.nan, dtype=precision)
    _MELT_ENERGY = np.full(nt,np.nan, dtype=precision)

    # Surface Mass Fluxes (8):
    _RAIN = np.full(nt,np.nan, dtype=precision)
    _SNOWFALL = np.full(nt,np.nan, dtype=precision)
    _EVAPORATION = np.full(nt,np.nan, dtype=precision)
    _SUBLIMATION = np.full(nt,np.nan, dtype=precision)
    _CONDENSATION = np.full(nt,np.nan, dtype=precision)
    _DEPOSITION = np.full(nt,np.nan, dtype=precision)
    _SURFACE_MELT = np.full(nt,np.nan, dtype=precision)
    _SURFACE_MASS_BALANCE = np.full(nt,np.nan, dtype=precision)

    # Subsurface Mass Fluxes (4):
    _REFREEZE = np.full(nt,np.nan, dtype=precision)
    _SUBSURFACE_MELT = np.full(nt,np.nan, dtype=precision)
    _RUNOFF = np.full(nt,np.nan, dtype=precision)
    _MASS_BALANCE = np.full(nt,np.nan, dtype=precision)

    # Other Information (11):
    _SNOW_HEIGHT = np.full(nt,np.nan, dtype=precision)
    _SNOW_WATER_EQUIVALENT = np.full(nt,np.nan, dtype=precision)
    _TOTAL_HEIGHT = np.full(nt,np.nan, dtype=precision)
    _SURFACE_ELEVATION = np.full(nt,np.nan, dtype=precision)
    _SURFACE_TEMPERATURE = np.full(nt,np.nan, dtype=precision)
    _SURFACE_HUMIDITY = np.full(nt,np.nan, dtype=precision)
    _SURFACE_ALBEDO = np.full(nt,np.nan, dtype=precision)
    _N_LAYERS = np.full(nt,np.nan, dtype=precision)     
    _FIRN_TEMPERATURE = np.full(nt,np.nan, dtype=precision)
    _FIRN_TEMPERATURE_CHANGE = np.full(nt,np.nan, dtype=precision)
    _FIRN_FACIE = np.zeros(nt, dtype ='int32')

    # Subsurface Variables (12):
    _LAYER_DEPTH = np.full((nt,max_layers), np.nan, dtype=precision)
    _LAYER_HEIGHT = np.full((nt,max_layers), np.nan, dtype=precision)
    _LAYER_DENSITY = np.full((nt,max_layers), np.nan, dtype=precision)
    _LAYER_TEMPERATURE = np.full((nt,max_layers), np.nan, dtype=precision)
    _LAYER_WATER_CONTENT = np.full((nt,max_layers), np.nan, dtype=precision)
    _LAYER_COLD_CONTENT = np.full((nt,max_layers), np.nan, dtype=precision)
    _LAYER_POROSITY = np.full((nt,max_layers), np.nan, dtype=precision)
    _LAYER_ICE_FRACTION = np.full((nt,max_layers), np.nan, dtype=precision)
    _LAYER_IRREDUCIBLE_WATER = np.full((nt,max_layers), np.nan, dtype=precision)
    _LAYER_REFREEZE = np.full((nt,max_layers), np.nan, dtype=precision)
    _LAYER_HYDRO_YEAR = np.full((nt,max_layers), np.nan, dtype=precision)
    _LAYER_GRAIN_SIZE = np.full((nt,max_layers), np.nan, dtype=precision)

    # ============================== #
    # AGGREGATION & OUTPUT REPORTING
    # ============================== #

    if model_spin_up == True:

        # Convert user-defined initial timestamp from datetime [ns] to timestamp index:
        initial_index = ((pd.to_datetime(initial_timestamp).to_numpy() - pd.to_datetime(time_start).to_numpy()).astype(dtype = np.float64) / (1e9 * dt)).astype(dtype = np.int32)

    else: 
        # Initial index is equal to the first timestamp in the METEO dataset (0):
        initial_index = 0

    if reduced_output == True:

        # Output variables are reported on user-defined output timestamps (converting from datetime [ns] to timestamp index):
        output_indexes = ((pd.read_csv(os.path.join(data_path,'output/output_timestamps',output_timestamps), header = None).to_numpy(dtype = np.datetime64) - \
                           METEO.time[0].data).astype(dtype = np.float64) / (1e9 * dt)).astype(dtype = np.int32)
        time_end_index = ((METEO.time[-1].data - METEO.time[0].data).astype(dtype = np.float64) / (1e9 * dt)).astype(dtype = np.int32)

        # Final simulation timestamp must be included in the output timestamps to prevent an error:
        if time_end_index not in output_indexes:
            output_indexes = np.append(output_indexes, time_end_index)

    else:

        # Output variables are reported on all simulation timestamps:
        output_indexes = np.arange(initial_index, initial_index + nt)

    # Aggregation timesteps for output variables between output timestamps:
    aggregation_timesteps = np.diff(np.insert(output_indexes,0,(initial_index - 1)))

    # ========= #
    # TIME LOOP
    # ========= #

    # Initial Values:
    accumulation = 1
    surface_temperature = 270
    annual_mass_balances = np.empty(0)
    cumulative_mass_balance = 0
    water_content = (np.array(GRID.get_liquid_water_content()) * np.array(GRID.get_height())).sum()
    cumulative_melt = 0.0
    Initial_Firn_Temperature = np.nan

    # Indexes:
    idx_agg = 0 # Aggregation index (index of the variable aggregation arrays)
    idx_res = 0 # Result index (index of the output/result variable arrays)

    for t in np.arange(len(METEO.time.values)):

        # ============= #
        # PRECIPITATION
        # ============= #

        # Calculate fresh snow density
        fresh_snow_density_allowed = ['Vionnet12','Schmucki14','constant']
        if fresh_snow_density_method =='Vionnet12':
            fresh_snow_density = np.maximum(109.0+6.0*(T2[t] - 273.16) + 26.0 * np.sqrt(U2[t]), minimum_fresh_snow_density)
        elif fresh_snow_density_method =='Schmucki14':
            fresh_snow_density = np.maximum(10.0 ** (3.28 + 0.03 * (T2[t] - 273.16) + (-0.36 if (T2[t] - 273.16) >= -14.0 else 0.0) - 0.75 * np.arcsin(np.sqrt(np.clip(RH2[t] / 100.0, 0.0, 1.0))) + 0.3 * np.log10(np.maximum(U2[t], 2.0))), minimum_fresh_snow_density)
        elif fresh_snow_density_method =='constant':
            fresh_snow_density = constant_fresh_snow_density
        else:
            raise ValueError("Fresh snow density method = \"{:s}\" is not allowed, must be one of {:s}".format(fresh_snow_density_method, ", ".join(fresh_snow_density_allowed)))

        # Derive snowfall [m] and rain rates [m w.e.]
        # Convert total precipitation [mm] to snowfall [m] and rain [m]
        SNOWFALL = (RRR[t] / 1000.0) * (water_density/fresh_snow_density) * (0.5*(-np.tanh((T2[t] - zero_temperature)) + 1.0))
        RAIN = (RRR[t] / 1000.0) - SNOWFALL * (fresh_snow_density/water_density)

        # if snowfall is smaller than the threshold
        if SNOWFALL < minimum_snowfall:
            SNOWFALL = 0.0

        # if rainfall is smaller than the threshold
        if RAIN < minimum_snowfall * (fresh_snow_density / water_density):
            RAIN = 0.0

        if SNOWFALL > 0.0:
            # Add a new snow node on top
            GRID.add_fresh_snow(SNOWFALL, fresh_snow_density, np.minimum(float(T2[t]),zero_temperature), int(HYDRO_YEAR[t]), grain_size_fresh_snow)
        else:
            GRID.set_fresh_snow_props_update_time(dt)

        # =========== #
        # REMESH GRID
        # =========== #

        # Update subsurface grid (if necessary)
        GRID.update_grid()

        # ======================================= #
        # ALBEDO & SHORTWAVE RADIATION COMPONENTS
        # ======================================= #       

        # Update Albedo
        albedo = update_albedo(GRID, surface_temperature)

        # Calculate net shortwave radiation
        SW_net = SWin[t] * (1 - albedo)

        # Penetrating SW radiation and subsurface melt
        if SW_net > 0.0:
            subsurface_melt, SW_penetrating = penetrating_radiation(GRID, SW_net, dt)
        else:
            subsurface_melt = 0.0
            SW_penetrating = 0.0

        # Calculate residual net shortwave radiation (penetrating part removed)
        sw_radiation_net = SW_net - SW_penetrating

        # ================= #
        # SURFACE ROUGHNESS
        # ================= #

        z0 = update_roughness(GRID)

        # ====================== #
        # SURFACE ENERGY BALANCE
        # ====================== #
        
        if LWin is not None:
            # Find new surface temperature (LW is directly supplied from meteorological data)
            fun, surface_temperature, lw_radiation_in, lw_radiation_out, sensible_heat_flux, latent_heat_flux, \
            subsurface_heat_flux, rain_heat_flux, q0, q2 = update_surface_temperature(GRID, z0, T2[t], RH2[t], PRES[t], sw_radiation_net, U2[t], RAIN, SLOPE, LWinput = LWin[t])

        else:
            # Find new surface temperature (LW is parametrised using fractional cloud cover)
            fun, surface_temperature, lw_radiation_in, lw_radiation_out, sensible_heat_flux, latent_heat_flux, \
            subsurface_heat_flux, rain_heat_flux, q0, q2 = update_surface_temperature(GRID, z0, T2[t], RH2[t], PRES[t], sw_radiation_net, U2[t], RAIN, SLOPE, N = N[t])

        # ============================ #
        # SURFACE MASS FLUXES [m w.e.]
        # ============================ #

        if surface_temperature < zero_temperature:
            sublimation = max(-latent_heat_flux / (water_density * latent_heat_sublimation), 0) * dt
            deposition = max(latent_heat_flux / (water_density * latent_heat_sublimation), 0) * dt
            evaporation = 0
            condensation = 0
        else:
            sublimation = 0
            deposition = 0
            evaporation = max(-latent_heat_flux / (water_density * latent_heat_vaporisation), 0) * dt
            condensation = max(latent_heat_flux / (water_density * latent_heat_vaporisation), 0) * dt

        # Ensure melt has occured and this is not just a residual from the SEB solver. 
        if surface_temperature ==  zero_temperature:

            # Melt energy in [W m^-2]
            melt_energy = max(0, sw_radiation_net + lw_radiation_in + lw_radiation_out + subsurface_heat_flux + rain_heat_flux +
                          sensible_heat_flux + latent_heat_flux)
        else:
            melt_energy = 0.0

        # Convert melt energy to melt mass [m w.e.]
        surface_melt = melt_energy * dt / (water_density * latent_heat_melting)
        cumulative_melt = cumulative_melt + surface_melt + subsurface_melt

        # Net mass change:
        net_mass_change = deposition - surface_melt - sublimation
        
        # Add layer mass [m w.e.]
        if net_mass_change > 0:
            pass
            #GRID.add_mass(net_mass_change) 

        # Remove layer mass [m w.e.]
        if net_mass_change < 0:
            GRID.remove_mass(-net_mass_change)

        # ============ # 
        # GLACIER MELT 
        # ============ # 

        # Exit node simulation if all snow/glacier layers are removed
        if GRID.get_number_layers() == 0:

            # Report that the node has melted to the terminal
            print(f"\t Node [X: {EASTING} , Y: {NORTHING} ] has melted!", flush=True)

            # Prematurely terminate node simulation and return output variables:    
            return (indY,indX, \
            _AIR_TEMPERATURE,_AIR_PRESSURE,_RELATIVE_HUMIDITY,_SPECIFIC_HUMIDITY,_WIND_SPEED,_FRACTIONAL_CLOUD_COVER, \
            _SHORTWAVE,_LONGWAVE,_SENSIBLE,_LATENT,_SUBSURFACE,_RAIN_HEAT_FLUX,_MELT_ENERGY, \
            _RAIN,_SNOWFALL,_EVAPORATION,_SUBLIMATION,_CONDENSATION,_DEPOSITION,_SURFACE_MELT,_SURFACE_MASS_BALANCE, \
            _REFREEZE,_SUBSURFACE_MELT,_RUNOFF,_MASS_BALANCE, \
            _SNOW_HEIGHT,_SNOW_WATER_EQUIVALENT,_TOTAL_HEIGHT,_SURFACE_ELEVATION,_SURFACE_TEMPERATURE,_SURFACE_HUMIDITY,_SURFACE_ALBEDO,_N_LAYERS,_FIRN_TEMPERATURE,_FIRN_TEMPERATURE_CHANGE,_FIRN_FACIE, \
            _LAYER_DEPTH,_LAYER_HEIGHT,_LAYER_DENSITY,_LAYER_TEMPERATURE,_LAYER_WATER_CONTENT,_LAYER_COLD_CONTENT,_LAYER_POROSITY,_LAYER_ICE_FRACTION, \
            _LAYER_IRREDUCIBLE_WATER,_LAYER_REFREEZE,_LAYER_HYDRO_YEAR,_LAYER_GRAIN_SIZE)
        
        # ======================== #
        # PERCOLATION & REFREEZING
        # ======================== #
        
        # Calculate surface water [m w.e.]
        surface_water = max(surface_melt + condensation - evaporation + RAIN, 0) 
        
        # Calculate run-off and refreezing
        Q , water_refrozen = percolation_refreezing(GRID, HYDRO_YEAR[t], surface_water, dt)

        # ================= #
        # THERMAL DIFFUSION
        # ================= #
    
        thermal_diffusion(GRID, BASAL, dt)

        # ================= #
        # SNOW METAMORPHISM
        # ================= #

        snow_metamorphism(GRID, dt)

        # ================= #
        # DRY DENSIFICATION
        # ================= #

        # Auxillary function for calculating accumulation for Ligtenberg et al. (2011) firn densification scheme:

        # Calculate annual accumulation when it is a new hydrological year (not the first year in case it is incomplete)
        if (HYDRO_YEAR[t] != HYDRO_YEAR[max(t-1, 0)]) and (HYDRO_YEAR[t] != (HYDRO_YEAR[0] + 1)):

            # Append annual mass balance and calculate accumulation (negative if ablation):
            annual_mass_balances = np.append(annual_mass_balances, cumulative_mass_balance)
            accumulation = np.mean(annual_mass_balances)

            # Reset the annual mass balance for the next hydrological year:
            cumulative_mass_balance = 0

        densification(GRID, dt, accumulation)

        # ============ #
        # MASS BALANCE
        # ============ #

        surface_mass_balance = SNOWFALL * (fresh_snow_density / water_density) + deposition - evaporation - sublimation - surface_melt
        mass_balance = surface_mass_balance - subsurface_melt + water_refrozen + ((np.array(GRID.get_liquid_water_content()) * np.array(GRID.get_height())).sum() - water_content)
        water_content = (np.array(GRID.get_liquid_water_content()) * np.array(GRID.get_height())).sum()
        cumulative_mass_balance +=  mass_balance

        # ================== #
        # INITIAL CONDITIONS
        # ================== #

        # Setup Aggregated Variable Arrays:
        if ((model_spin_up == True) and (t == initial_index)) or ((model_spin_up == False) and (t == 0)):

            # Aggregated Meteorological Data (6):
            AIR_TEMPERATURE_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            AIR_PRESSURE_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            RELATIVE_HUMIDITY_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            SPECIFIC_HUMIDITY_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            WIND_SPEED_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            FRACTIONAL_CLOUD_COVER_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)

            # Aggregated Energy Fluxes (7):
            SHORTWAVE_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            LONGWAVE_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            SENSIBLE_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            LATENT_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            SUBSURFACE_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            RAIN_FLUX_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            MELT_ENERGY_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)

            # Aggregated Surface Mass Fluxes (8):
            RAIN_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            SNOWFALL_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            EVAPORATION_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            SUBLIMATION_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            CONDENSATION_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            DEPOSITION_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            SURFACE_MELT_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            SURFACE_MASS_BALANCE_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)

            # Aggregated Subsurface Mass Fluxes (4):
            REFREEZING_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            SUSBSURFACE_MELT_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            RUNOFF_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
            MASS_BALANCE_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)

            # Reset result step index
            idx_agg = 0

            # Calculate initial firn temperature
            Index_Depth = np.searchsorted(GRID.get_depth(), firn_temperature_depth, side="left")   
            Initial_Firn_Temperature = GRID.get_temperature()[min(Index_Depth, GRID.get_number_layers() - 1)] - zero_temperature

        # ================ #
        # DATA AGGREGATION
        # ================ #

        # Store Aggregated Variables:
        if ((model_spin_up == True) and (t >= initial_index)) or (model_spin_up == False):

            # Aggregated Meteorological Data (6):
            AIR_TEMPERATURE_AGG[idx_agg] = T2[t] - zero_temperature
            AIR_PRESSURE_AGG[idx_agg] = PRES[t]
            RELATIVE_HUMIDITY_AGG[idx_agg] = RH2[t]
            SPECIFIC_HUMIDITY_AGG[idx_agg] = q2
            WIND_SPEED_AGG[idx_agg] = U2[t]
            if N is not None:
                FRACTIONAL_CLOUD_COVER_AGG[idx_agg] = N[t]

            # Aggregated Energy Fluxes (7):
            SHORTWAVE_AGG[idx_agg] = sw_radiation_net
            LONGWAVE_AGG[idx_agg] = lw_radiation_in + lw_radiation_out
            SENSIBLE_AGG[idx_agg] = sensible_heat_flux
            LATENT_AGG[idx_agg] = latent_heat_flux
            SUBSURFACE_AGG[idx_agg] = subsurface_heat_flux
            RAIN_FLUX_AGG[idx_agg] = rain_heat_flux
            MELT_ENERGY_AGG[idx_agg] = melt_energy

            # Aggregated Surface Mass Fluxes (8):
            RAIN_AGG[idx_agg] = RAIN
            SNOWFALL_AGG[idx_agg] = SNOWFALL * (fresh_snow_density/water_density)
            EVAPORATION_AGG[idx_agg] = evaporation
            SUBLIMATION_AGG[idx_agg] = sublimation
            CONDENSATION_AGG[idx_agg] = condensation
            DEPOSITION_AGG[idx_agg] = deposition
            SURFACE_MELT_AGG[idx_agg] = surface_melt
            SURFACE_MASS_BALANCE_AGG[idx_agg] = surface_mass_balance

            # Aggregated Subsurface Mass Fluxes (4):
            REFREEZING_AGG[idx_agg] = water_refrozen
            SUSBSURFACE_MELT_AGG[idx_agg] = subsurface_melt
            RUNOFF_AGG[idx_agg] = Q
            MASS_BALANCE_AGG[idx_agg] = mass_balance 

            # Note: other variables are instantaneously reported and not aggregated!

            # Increase aggregation index:
            idx_agg += 1  

        # ============== #
        # RESULT WRITING
        # ============== #

        if (t in output_indexes):

            # Aggregated Meteorological Data (6):
            _AIR_TEMPERATURE[idx_res] = AIR_TEMPERATURE_AGG.mean()
            _AIR_PRESSURE[idx_res] = AIR_PRESSURE_AGG.mean()
            _RELATIVE_HUMIDITY[idx_res] = RELATIVE_HUMIDITY_AGG.mean()
            _SPECIFIC_HUMIDITY[idx_res] = SPECIFIC_HUMIDITY_AGG.mean()
            _WIND_SPEED[idx_res] = WIND_SPEED_AGG.mean()
            _FRACTIONAL_CLOUD_COVER[idx_res] = FRACTIONAL_CLOUD_COVER_AGG.mean()

            # Surface Energy Fluxes (Average Aggregated) (7):
            _SHORTWAVE[idx_res] = SHORTWAVE_AGG.mean()
            _LONGWAVE[idx_res] = LONGWAVE_AGG.mean()
            _SENSIBLE[idx_res] = SENSIBLE_AGG.mean()
            _LATENT[idx_res] = LATENT_AGG.mean()
            _SUBSURFACE[idx_res] = SUBSURFACE_AGG.mean()
            _RAIN_HEAT_FLUX[idx_res] = RAIN_FLUX_AGG.mean()
            _MELT_ENERGY[idx_res] = MELT_ENERGY_AGG.mean()

            # Surface Mass Fluxes (Cumulative Aggregated) (8):
            _RAIN[idx_res] = RAIN_AGG.sum()
            _SNOWFALL[idx_res] = SNOWFALL_AGG.sum()
            _EVAPORATION[idx_res] = EVAPORATION_AGG.sum()
            _SUBLIMATION[idx_res] = SUBLIMATION_AGG.sum()
            _CONDENSATION[idx_res] = CONDENSATION_AGG.sum()
            _DEPOSITION[idx_res] = DEPOSITION_AGG.sum()
            _SURFACE_MELT[idx_res] = SURFACE_MELT_AGG.sum()
            _SURFACE_MASS_BALANCE[idx_res] = SURFACE_MASS_BALANCE_AGG.sum()

            # Subsurface Mass Fluxes (Cumulative Aggregated) (4):
            _REFREEZE[idx_res] = REFREEZING_AGG.sum()
            _SUBSURFACE_MELT[idx_res] = SUSBSURFACE_MELT_AGG.sum()
            _RUNOFF[idx_res] = RUNOFF_AGG.sum()
            _MASS_BALANCE[idx_res] = MASS_BALANCE_AGG.sum()

            # Other Information (Instantaneous) (10):
            _SNOW_HEIGHT[idx_res] = GRID.get_total_snowheight()
            _SNOW_WATER_EQUIVALENT[idx_res] = np.sum(np.asarray(GRID.get_snow_heights()) * (np.asarray(GRID.get_snow_densities()) / water_density))
            _TOTAL_HEIGHT[idx_res] = GRID.get_total_height()
            _SURFACE_ELEVATION[idx_res] = GRID.get_base_elevation() + GRID.get_total_height()
            _SURFACE_TEMPERATURE[idx_res] = surface_temperature - zero_temperature
            _SURFACE_HUMIDITY[idx_res] = q0
            _SURFACE_ALBEDO[idx_res] = albedo
            _N_LAYERS[idx_res] = GRID.get_number_layers()

            # Calculate Firn temperatures:
            Index_Depth = np.searchsorted(GRID.get_depth(), firn_temperature_depth, side="left")
            _FIRN_TEMPERATURE[idx_res] = GRID.get_temperature()[min(Index_Depth, GRID.get_number_layers() - 1)] - zero_temperature
            _FIRN_TEMPERATURE_CHANGE[idx_res] = _FIRN_TEMPERATURE[idx_res] - Initial_Firn_Temperature

            # Determine Firn Facie:
            if GRID.get_temperature()[min(Index_Depth, GRID.get_number_layers() - 1)] - zero_temperature > 0.1:
                _FIRN_FACIE[idx_res] = 4
            elif cumulative_melt == 0:
                _FIRN_FACIE[idx_res] = 1
            elif not np.any(GRID.get_firn_refreeze()):
                _FIRN_FACIE[idx_res] = 2
            else:
                _FIRN_FACIE[idx_res] = 3

            # Subsurface Variables (Instantaneous) (11):
            if full_field:
                if GRID.get_number_layers() > max_layers:
                    _LAYER_DEPTH[idx_res, 0:max_layers] = GRID.get_depth()[0:max_layers]
                    _LAYER_HEIGHT[idx_res, 0:max_layers] = GRID.get_height()[0:max_layers]
                    _LAYER_DENSITY[idx_res, 0:max_layers] = GRID.get_density()[0:max_layers]
                    _LAYER_TEMPERATURE[idx_res, 0:max_layers] = np.asarray(GRID.get_temperature()[0:max_layers]) - zero_temperature
                    _LAYER_WATER_CONTENT[idx_res, 0:max_layers] = GRID.get_liquid_water_content()[0:max_layers]
                    _LAYER_COLD_CONTENT[idx_res, 0:max_layers] = GRID.get_cold_content()[0:max_layers]
                    _LAYER_POROSITY[idx_res, 0:max_layers] = GRID.get_porosity()[0:max_layers]
                    _LAYER_ICE_FRACTION[idx_res, 0:max_layers] = GRID.get_ice_fraction()[0:max_layers]
                    _LAYER_IRREDUCIBLE_WATER[idx_res, 0:max_layers] = GRID.get_irreducible_water_content()[0:max_layers]
                    _LAYER_REFREEZE[idx_res, 0:max_layers] = GRID.get_refreeze()[0:max_layers]
                    _LAYER_GRAIN_SIZE[idx_res, 0:max_layers] = GRID.get_grain_size()[0:max_layers]
                else:
                    _LAYER_DEPTH[idx_res, 0:GRID.get_number_layers()] = GRID.get_depth()
                    _LAYER_HEIGHT[idx_res, 0:GRID.get_number_layers()] = GRID.get_height()
                    _LAYER_DENSITY[idx_res, 0:GRID.get_number_layers()] = GRID.get_density()
                    _LAYER_TEMPERATURE[idx_res, 0:GRID.get_number_layers()] = np.asarray(GRID.get_temperature()) - zero_temperature
                    _LAYER_WATER_CONTENT[idx_res, 0:GRID.get_number_layers()] = GRID.get_liquid_water_content()
                    _LAYER_COLD_CONTENT[idx_res, 0:GRID.get_number_layers()] = GRID.get_cold_content()
                    _LAYER_POROSITY[idx_res, 0:GRID.get_number_layers()] = GRID.get_porosity()
                    _LAYER_ICE_FRACTION[idx_res, 0:GRID.get_number_layers()] = GRID.get_ice_fraction()
                    _LAYER_IRREDUCIBLE_WATER[idx_res, 0:GRID.get_number_layers()] = GRID.get_irreducible_water_content()
                    _LAYER_REFREEZE[idx_res, 0:GRID.get_number_layers()] = GRID.get_refreeze()
                    _LAYER_HYDRO_YEAR[idx_res, 0:GRID.get_number_layers()] = GRID.get_hydro_year()
                    _LAYER_GRAIN_SIZE[idx_res, 0:GRID.get_number_layers()] = GRID.get_grain_size()
            else:
                _LAYER_DEPTH = None
                _LAYER_HEIGHT = None
                _LAYER_DENSITY = None
                _LAYER_TEMPERATURE = None
                _LAYER_WATER_CONTENT = None
                _LAYER_COLD_CONTENT = None
                _LAYER_POROSITY = None
                _LAYER_ICE_FRACTION = None
                _LAYER_IRREDUCIBLE_WATER = None
                _LAYER_REFREEZE = None
                _LAYER_HYDRO_YEAR = None
                _LAYER_GRAIN_SIZE = None

            # Increase result index:
            idx_res += 1

            # Reset Aggregation Arrays:
            if idx_res < nt:

                # Aggregated Meteorological Data (6):
                AIR_TEMPERATURE_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                AIR_PRESSURE_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                RELATIVE_HUMIDITY_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                SPECIFIC_HUMIDITY_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                WIND_SPEED_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                FRACTIONAL_CLOUD_COVER_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)                

                # Aggregated Energy Fluxes (7):
                SHORTWAVE_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                LONGWAVE_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                SENSIBLE_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                LATENT_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                SUBSURFACE_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                RAIN_FLUX_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                MELT_ENERGY_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)

                # Aggregated Surface Mass Fluxes (8):
                SNOWFALL_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                RAIN_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                EVAPORATION_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                SUBLIMATION_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                CONDENSATION_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                DEPOSITION_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                SURFACE_MELT_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                SURFACE_MASS_BALANCE_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)

                # Aggregated Subsurface Mass Fluxes (4):
                REFREEZING_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                SUSBSURFACE_MELT_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                RUNOFF_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)
                MASS_BALANCE_AGG = np.full(aggregation_timesteps[idx_res], np.nan, dtype=precision)

                # Reset aggregation index
                idx_agg = 0        

    # ============================================================================================================================= #

    return (indY,indX, \
            _AIR_TEMPERATURE,_AIR_PRESSURE,_RELATIVE_HUMIDITY,_SPECIFIC_HUMIDITY,_WIND_SPEED,_FRACTIONAL_CLOUD_COVER, \
            _SHORTWAVE,_LONGWAVE,_SENSIBLE,_LATENT,_SUBSURFACE,_RAIN_HEAT_FLUX,_MELT_ENERGY, \
            _RAIN,_SNOWFALL,_EVAPORATION,_SUBLIMATION,_CONDENSATION,_DEPOSITION,_SURFACE_MELT,_SURFACE_MASS_BALANCE, \
            _REFREEZE,_SUBSURFACE_MELT,_RUNOFF,_MASS_BALANCE, \
            _SNOW_HEIGHT,_SNOW_WATER_EQUIVALENT,_TOTAL_HEIGHT,_SURFACE_ELEVATION,_SURFACE_TEMPERATURE,_SURFACE_HUMIDITY,_SURFACE_ALBEDO,_N_LAYERS,_FIRN_TEMPERATURE,_FIRN_TEMPERATURE_CHANGE,_FIRN_FACIE, \
            _LAYER_DEPTH,_LAYER_HEIGHT,_LAYER_DENSITY,_LAYER_TEMPERATURE,_LAYER_WATER_CONTENT,_LAYER_COLD_CONTENT,_LAYER_POROSITY,_LAYER_ICE_FRACTION, \
            _LAYER_IRREDUCIBLE_WATER,_LAYER_REFREEZE,_LAYER_HYDRO_YEAR,_LAYER_GRAIN_SIZE)

# ====================================================================================================================
