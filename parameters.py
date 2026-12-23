"""
    ==================================================================

                FRICOSIPY PARAMETERS & PARAMETERISATIONS FILE

        This file enables the user to modify the parameterisations
        of the model's physical processes and their associated
        paramaters as well as the simulation's initial conditions. 

    ==================================================================
"""

# ======================= #
# MODEL PARAMETERISATIONS 
# ======================= #

# Surface Energy Balance
albedo_method = 'Oerlemans98'                     # Options: ['Oerlemans98','Bougamont05']
penetrating_radiation_method = 'Bintanja95'       # Options: ['Bintanja95','disabled']
surface_roughness_method = 'Moelg12'              # Options: ['Moelg12','constant']
saturation_vapour_pressure_method = 'Sonntag94'   # Options: ['Murray67','Sonntag94']

# Multi-layer Subsurface Model
precipitation_method = 'standard'                 # Options: ['standard','Mattea21']
fresh_snow_density_method = 'constant'            # Options: ['Vionnet12','Schmucki14','constant']
thermal_conductivity_method = 'Calonne19'         # Options: ['Calonne19','Sturm97','bulk-volumetric']
specific_heat_method = 'Yen81'                    # Options: ['Yen81','bulk-volumetric']
standard_percolation_method = 'bucket'            # Options: ['bucket','Darcy']
preferential_percolation_method = 'disabled'      # Options: ['Marchenko17','disabled']
hydraulic_conductivity_method = 'Calonne12'       # Options: ['Shimizu70','Calonne12'] (Darcy only)
irreducible_water_content_method = 'Coleou98'     # Options: ['Coleou98','constant']
snow_firn_densification_method = 'Anderson76'     # Options: ['Anderson76','Ligtenberg11','hybrid','disabled']
ice_densification_method = 'Wilkinson88'          # Options: ['Wilkinson88','disabled']
snow_metamorphism_method = 'Katsushima09'         # Options: ['Katsushima09','disabled']

# ================ #
# MODEL PARAMETERS 
# ================ #

# General Model Parameters:
dt = 3600                                       # Simulation time step [s] (minimum: 3600 s / hour)
max_depth = 50                                  # Maximum simulation depth [m]
max_layers = 200                                # Maximum number of subsurface layers               

# Meteorological Input Parameters:
z = 2.0                                         # Meteorological data measurement height [m] (typically 2m)
air_temperature_lapse_rate = -0.006             # Air temperature lapse rate [°C m-1] (default = -0.006)
air_temperature_offset = 0.0                    # Air temperature offset for adjusting data in meteorlogical forcing [°C] (default = 0.0 - no modification)
precipitation_lapse_rate = 0.0004               # Precipitation lapse rate [% m-1] (default = 0.0004)
precipitation_multiplier = 1.0                  # Scaling factor for adjusting precipitation data in meteorlogical forcing [-] (default = 0.0 - no modification)
minimum_snowfall = 0.00001                      # Minimum snowfall per time step in m which is added as new snow [m] (lower values can cause numerical instability)

# Key Physical Processes Parameters:
albedo_fresh_snow = 0.85                        # Albedo of fresh snow [-] (default = 0.85)
albedo_firn = 0.52                              # Albedo of firn [-] (default = 0.52)
albedo_ice = 0.30                               # Albedo of ice [-] (default = 0.30)
albedo_characteristic_snow_depth = 3.0          # Characteristic scale for snow depth [cm]
cloud_transmissivity_coeff_alpha = 0.233        # (Greuell et al. 1997) Cloud transmissivity coefficient alpha [-] (default = 0.233)
cloud_transmissivity_coeff_beta = 0.415         # (Greuell et al. 1997) Cloud transmissivity coefficient beta [-] (default = 0.415) 
subsurface_interpolation_depth_1 = 0.06         # First depth for temperature interpolation which is used for calculation of subsurface/ground heat flux [m] (default = 0.06)
subsurface_interpolation_depth_2 = 0.10         # Second depth for temperature interpolation which is used for calculation of subsurface/ground heat flux [m] (default = 0.10)
basal_heat_flux = 35                            # Basal / Geothermal heat flux [mW m-2] (default = 35)
snow_ice_threshold = 830.0                      # Snow-ice density threshold [kg m-3] (default = 830)
surface_emission_coeff = 0.99                   # Surface emission coefficient for snow/ice [-] (default = 0.99)
firn_temperature_depth = 20.0                   # Depth at which firn temperature is measured [m] (default = 20)
grain_size_fresh_snow = 0.1                     # Grain size of fresh snow [mm] (default = 0.1)

# Parameterisation choice specifc:
extinction_coeff_snow = 17.1                    # (Bintanja & van den Broeke 1995) Extinction coefficient for snow [m-1] (default =  17.1)
extinction_coeff_ice = 2.5                      # (Bintanja & van den Broeke 1995) Extinction coefficient for ice [m-1] (default =  2.5)
albedo_decay_timescale_wet = 15                 # (Bougamont et al. 2005) Albedo decay timescale (melting surface) [days] (default = 15)
albedo_decay_timescale_dry = 30                 # (Bougamont et al. 2005) Albedo decay timescale (dry snow surface) [days] (default = 30)
albedo_decay_timescale_dry_adjustment = 7       # (Bougamont et al. 2005) Albedo dry snow decay timescale increase at negative temperatures [day °C-1] (default = 7)
albedo_decay_timescale_threshold = -10.0        # (Bougamont et al. 2005) Albedo temperature threshold for dry snow decay timescale increase [°C] (default = -10)
albedo_decay_timescale = 22                     # (Oerlemans & Knapp 1998) Albedo decay timescale (constant) [days] (default = 22)
surface_roughness_fresh_snow = 0.24             # (Moelg et al. 2012) Surface roughness length for fresh snow [mm] (default = 0.24)
surface_roughness_ice = 1.7                     # (Moelg et al. 2012) Surface roughness length for ice [mm] (default = 1.7)
surface_roughness_firn = 4.0                    # (Moelg et al. 2012) Surface roughness length for aged snow [mm] (default = 4)
surface_roughness_timescale = 0.0026            # (Moelg et al. 2012) Roughness length timescale [hours] (default = 0.0026)
cloud_emissivity = 0.96                         # (Konzelmann et al. 1994) Emissivity of clouds [-] (default = 0.96)
clear_sky_emissivity_coeff = 0.484              # (Konzelmann et al. 1994) Clear sky emissivity coefficient [-] (default = 0.484)
constant_fresh_snow_density = 250.              # (Constant - fresh snow_density_method) Constant density of freshly fallen snow [kg m-3]
minimum_fresh_snow_density = 80.                # (Vionnet et. al. 2012) [Crocus] or (Schmucki et al. 2014) [SNOWPACK] Minimum density of freshly fallen snow [kg m-3] (lower values can cause numerical instability) (default = 80)
constant_surface_roughness = 0.001              # (Constant - surface_roughness_method) Surface roughness constant [m]
preferential_percolation_depth = 3.0            # (Marchenko et al. 2017) Characteristic preferential percolation depth [m] (default = 4)
constant_irreducible_water_content = 0.02       # (Constant - irreducible_water_content_method) [-] (default = 0.02)
snow_settling_rate_coeff = 2.8e-6               # (Anderson, 1976) Snow settling rate coefficient (default = 2.8e-6)
snow_settling_density_threshold = 150           # (Anderson, 1976) Snow settling density threshold (default = 150)
base_snow_viscosity = 3.7e7                     # (Anderson, 1976) Base snow viscosity (default = 3.7e7)
snow_viscosity_temperature_coeff = 0.081        # (Anderson, 1976) Snow viscosity temperature coefficient (default = 0.081)
snow_viscosity_density_coeff = 0.018            # (Anderson, 1976) Snow viscosity density coefficient (default = 0.0018)
MO550_intercept_regression_coeff = 1.042        # (Ligtenberg et al. 2011) MO intercept regression coefficient for densities < 550 kg m-3 (default Ligtenberg (Antarctica) = 1.435 ; alternative - Kuipers Munneke (Greenland) = 1.042)
MO550_gradient_regression_coeff = 0.0916        # (Ligtenberg et al. 2011) MO gradient  regression coefficient for densities < 550 kg m-3 (default Ligtenberg (Antarctica) = 0.151 ; alternative - Kuipers Munneke (Greenland) = 0.0916)
MO830_intercept_regression_coeff = 1.734        # (Ligtenberg et al. 2011) MO intercept regression coefficient for densities > 550 kg m-3 (default Ligtenberg (Antarctica) = 2.366 ; alternative - Kuipers Munneke (Greenland) = 1.734)
MO830_gradient_regression_coeff = 0.2039        # (Ligtenberg et al. 2011) MO gradient  regression coefficient for densities > 550 kg m-3 (default Ligtenberg (Antarctica) = 0.293 ; alternative - Kuipers Munneke (Greenland) = 0.2039)
densification_transition_min = 530              # (Hybrid) Densification minimum threshold (Anderson, 1976 method used below this value for low density 'snow'; weighted linear transition above)
densification_transition_max = 570              # (Hybrid) Densification maximum threshold (Ligtenberg et al. 2011 method used above this value for high density 'firn'; weighted linear transition below)

# ============================ #
# SUBSURFACE REMESHING OPTIONS 
# ============================ #

minimum_snow_layer_height = 0.0005              # Minimum layer height [m]
maximum_snow_layer_height = 0.10                # Maximum height of fine layers [m]
maximum_coarse_layer_height = 0.30              # Maximum height of coarse layers [m]
coarse_layer_threshold = 21.                    # Threshold depth at which fine near surface layers are merged into coarser deep layers [m]
maximum_glacier_layer_height = 1.00             # Maximum height of glacier layers [m]

# ================== #
# INITIAL CONDITIONS
# ================== #

initial_snowheight = 2.00                       # Initial snowheight [m]
initial_snow_layer_heights = 0.10               # Initial thickness of snow layers [m]
initial_snow_grain_size = 0.10                  # Initial snow grain size [mm]
initial_ice_grain_size = 5.0                    # Initial ice grain size [mm]
initial_glacier_height = 20.0                   # Initial glacier height (without snowlayers) [m]
initial_glacier_layer_heights = 1.0             # Initial thickness of glacier ice layers [m]
initial_upper_snowpack_density = 250.0          # Top density for initial snowpack [kg m-3]
initial_lower_snowpack_density = 275.0          # Bottom density for initial snowpack [kg m-3]
initial_upper_temperature = -3.0                # Upper boundary condition for initial temperature profile [°C]
initial_lower_temperature = -1.0                # Lower boundary condition for initial temperature profile [°C] 
