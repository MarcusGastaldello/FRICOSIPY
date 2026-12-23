---
og_title: FRICOSIPY | Parameters 
og_description: A brief guide to optimum parameter selection for a FRICOSIPY simulation
---

# Parameters

For any *FRICOSIPY* simulation, it is important to properly customise the model's parameters and parameterisations by modifying the file: `parameters.py`. 

<hr style="height:2px; background-color:#8b8b8b; border:none;" />

## Model Parameterisations

The *FRICOSIPY* model enables the user to customise the parameterisations used to model key physical processes.  The following tables provide links to the original source literature of the paramterisations and the section of this documentation that explains its implementation in the model.

<hr style="height:1px; background-color:#8b8b8b; border:none;" />

### Surface Energy Balance

| Parameterisation | Default method | Alternative methods |
|---|---|---|
| [**Surface albedo**](https://fricosipy.readthedocs.io/en/latest/surface_energy_balance/#albedo-parameterisations) | [Oerlemans & Knap (1998)](https://doi.org/10.3189/S0022143000002574) | [Bougamont et al. (2005)](https://doi.org/10.1029/2005JF000348) | 
| [**Penetrating radiation**](https://fricosipy.readthedocs.io/en/latest/surface_energy_balance/#penetrating-radiation-parameterisation) | [Bintanja & van den Broeke (1998)](https://doi.org/10.1175/1520-0450(1995)034<0902:TSEBOA>2.0.CO;2) | Disabled | 
| [**Surface roughness**](https://fricosipy.readthedocs.io/en/latest/surface_energy_balance/#surface-roughness-parameterisation) | [Moelg et al. (2012)](https://doi.org/10.5194/tc-6-1445-2012) | Constant | 
| [**Saturation vapour pressure**](https://fricosipy.readthedocs.io/en/latest/surface_energy_balance/#saturation-vapour-pressure-parameterisation) | [Sonntag (1994)](https://doi.org/10.1127/metz/3/1994/51) | [Murray (1967)](https://doi.org/10.1175/1520-0450(1967)006<0203:OTCOSV>2.0.CO;2) [Magnus-Tetens] | 
| [**Incoming longwave radiation**](https://fricosipy.readthedocs.io/en/latest/surface_energy_balance/#longwave-radiation-parameterisation) | [Konzelmann (1994)](https://doi.org/10.1016/0921-8181(94)90013-2) | [Input LWin data] |

<hr style="height:1px; background-color:#8b8b8b; border:none;" />

### Multi-layer Subsurface Model

| Parameterisation | Default method | Alternative methods |
|---|---|---|
| [**Precipitation**](https://fricosipy.readthedocs.io/en/latest/subsurface_model/#precipitation) | Standard | [Mattea et al. (2021)](https://doi.org/10.5194/tc-15-3181-2021) |
| [**Fresh snow density**]() | Constant | [Vionnet et al. (2012)](https://doi.org/10.5194/gmd-5-773-2012) [Crocus] or <br> [Schmucki et al. (2014)](https://doi.org/10.1016/j.coldregions.2013.12.004) [SNOWPACK] |
| [**Thermal conductivity**](https://fricosipy.readthedocs.io/en/latest/subsurface_model/#thermal-conductivitiy-parameterisations) | [Calonne et al. (2019)](https://doi.org/10.1029/2019GL085228) | [Sturm (1997)](https://doi.org/10.3189/S0022143000002781) or <br> Bulk-volumetric |
| [**Specific heat capacity**](https://fricosipy.readthedocs.io/en/latest/subsurface_model/#specific-heat-capacity-parameterisations) | [Yen (1981)](https://apps.dtic.mil/sti/citations/ADA103734) | Bulk-volumetric |
| [**Standard percolation**](https://fricosipy.readthedocs.io/en/latest/subsurface_model/#percolation-refreezing) | Bucket | [Hirashima et al., 2010](https://doi.org/10.1016/j.coldregions.2010.09.003) [Darcy] |
| [**Preferential percolation**](https://fricosipy.readthedocs.io/en/latest/subsurface_model/#preferential-percolation-parameterisations) | Disabled | [Marchenko et al. (2017)](https://doi.org/10.3389/feart.2017.00016) |
| [**Hydraulic conductivity**](https://fricosipy.readthedocs.io/en/latest/subsurface_model/#hydraulic-conductivitiy-parameterisations) | [Calonne et al. (2012)](https://doi.org/10.5194/tc-6-939-2012) | [Shimzu (1970)](https://hdl.handle.net/2115/20234) |
| [**Irreducible water content**](https://fricosipy.readthedocs.io/en/latest/subsurface_model/#irreducible-water-content-parameterisations) | [Coléou and Lesaffre (1998)](https://doi.org/10.3189/1998AoG26-1-64-68)| Constant |
| [**Snow & Firn densification**](https://fricosipy.readthedocs.io/en/latest/subsurface_model/#firn-densification-parameterisations) | [Anderson (1976)](https://repository.library.noaa.gov/view/noaa/6392) | [Ligtenberg et al. (2011)](https://doi.org/10.5194/tc-5-809-2011) or <br> Hybrid |
| [**Ice densification**](https://fricosipy.readthedocs.io/en/latest/subsurface_model/#ice-densification-parameterisations) | [Wilkinson et al. (1988)](https://doi.org/10.3189/S0022143000009047) | Disabled |
| [**Snow metamorphism**](https://fricosipy.readthedocs.io/en/latest/subsurface_model/#snow-metamorphism-parameterisations) | [Katsushima et al. (2009)](https://doi.org/10.1016/j.coldregions.2009.09.002) | [None] | 

!!! note
    If you have any reccomendations for improved or alternative parameterisations, [please contact the model developers](https://fricosipy.readthedocs.io/en/latest/contact/). The modular design of *FRICOSIPY* means that it is relatively straightforward to add new parameterisations into the model for upcoming releases.

<hr style="height:2px; background-color:#8b8b8b; border:none;" />

## Model Parameters

The following tables list all the parameters in the *FRICOSIPY* model alongside their default values.

<hr style="height:1px; background-color:#8b8b8b; border:none;" />

### General Model Parameters

| <small>Parameter | Value | Units | Description |
|:---|:---:|:---:|---|
| `dt`          | 3600 | s | Simulation time step |
| `max_depth`   | 50   | m | Maximum simulation depth |
| `max_layers`  | 200 | – | Maximum number of subsurface layers |

<hr style="height:1px; background-color:#8b8b8b; border:none;" />

### Meteorological Input Parameters

| Parameter | Value | Units | Description |
|-----|:---:|:---:|---|
| `z` | 2.0                              | m | Meteorological data measurement height |
| `air_temperature_lapse_rate` | -0.006  | °C m$^{-1}$ | Air temperature lapse rate |
| `air_temperature_offset`   | 0.0       | °C | Air temperature offset |
| `precipitation_lapse_rate` | 0.0004    | % m$^{-1}$ | Precipitation lapse rate |
| `precipitation_multiplier` | 1.0       | – | Multiplicative scaling factor for precipitation data |
| `minimum_snowfall` | 0.00001           | m | Minimum snowfall per simulation timestep |

<hr style="height:1px; background-color:#8b8b8b; border:none;" />

### Key Physical Processes Parameters

| Parameter | Value | Units | Description |
|:---|:---:|:---:|---|
| `albedo_fresh_snow` | 0.85                        | – | Albedo of fresh snow |
| `albedo_firn` | 0.52                              | – | Albedo of firn |
| `albedo_ice` | 0.30                               | – | Albedo of ice |
| `albedo_characteristic_snow_depth` | 3.0          | cm | Characteristic scale for snow depth |
| `cloud_transmissivity_coeff_alpha` | 0.233        | – | Cloud transmissivity coefficient alpha |
| `cloud_transmissivity_coeff_beta` | 0.415         | – | Cloud transmissivity coefficient beta |
| `subsurface_interpolation_depth_1` | 0.06         | m | First depth for temperature interpolation which is used for calculation of subsurface/ground heat flux |
| `subsurface_interpolation_depth_2` | 0.10         | m | Second depth for temperature interpolation which is used for calculation of subsurface/ground heat flux |
| `basal_heat_flux` | 35                            | mW m$^{-2}$ | Basal / Geothermal heat flux |
| `snow_ice_threshold` | 830.0                      | kg m$^{-3}$ | Snow / ice threshold (pore close-off density) |
| `surface_emission_coeff` | 0.99                   | – | Surface emission coefficient for snow/ice |
| `firn_temperature_depth` | 20.0                   | m | Depth at which firn temperature is measured |
| `grain_size_fresh_snow` | 0.1                     | mm | Grain size of fresh snow |

<hr style="height:1px; background-color:#8b8b8b; border:none;" />

### Parameterisation-choice specifc Parameters

| Parameter | Value | Units | Description |
|:---|:---:|:---:|---|
| `extinction_coeff_snow` | 17.1                    | m$^{-1}$ | *(Bintanja & van den Broeke, 1998)* Extinction coefficient for snow |
| `extinction_coeff_ice` | 2.5                      | m$^{-1}$ | *(Bintanja & van den Broeke, 1998)* Extinction coefficient for ice |
| `albedo_decay_timescale` | 22                     | days | *(Oerlemans & Knap, 1998)* Albedo decay timescale (constant) |
| `albedo_decay_timescale_wet` | 15                 | days | *(Bougamont et al., 2005)* Albedo decay timescale (melting surface) |
| `albedo_decay_timescale_dry` | 30                 | days | *(Bougamont et al., 2005)* Albedo decay timescale (dry snow surface) |
| `albedo_decay_timescale_dry_adjustment` | 7       | day K$^{-1}$ | *(Bougamont et al., 2005)* Albedo dry snow decay timescale increase at negative temperatures |
| `albedo_decay_timescale_threshold` | -10.0        | °C | *(Bougamont et al., 2005)* Albedo temperature threshold for dry snow decay timescale increase |
| `surface_roughness_fresh_snow` | 0.24             | mm | *(Moelg et al., 2012)* Surface roughness length for fresh snow |
| `surface_roughness_ice` | 1.7                     | mm | *(Moelg et al., 2012)* Surface roughness length for ice |
| `surface_roughness_firn` | 4.0                    | mm | *(Moelg et al., 2012)* Surface roughness length for aged snow |
| `surface_roughness_timescale` | 0.0026            | hours | *(Moelg et al., 2012)* Roughness length timescale |
| `cloud_emissivity` | 0.96                         | – | *(Konzelmann et al., 1994)* Emissivity of clouds |
| `clear_sky_emissivity_coeff` | 0.484              | – | *(Konzelmann et al., 1994)* Clear sky emissivity coefficient |
| `constant_fresh_snow_density` | 250               | kg m$^{-3}$ | *(Constant - snow_density_method)* Constant density of freshly fallen snow |
| `minimum_fresh_snow_density` | 80                 | kg m$^{-3}$ | *(Vionnet et. al., 2012 or Schmucki et al., 2014)* Minimum density of freshly fallen snow |
| `constant_surface_roughness` | 0.001              | m | *(Constant - surface_roughness_method)* Surface roughness constant |
| `preferential_percolation_depth` | 4.0            | m | *(Marchenko et al., 2017)* Characteristic preferential percolation depth |
| `constant_irreducible_water_content` | 0.02       | - | *(Constant - irreducible_water_content_method)* Constant irreducible water content |
| `snow_settling_rate_coeff` | 2.8 x10$^{-6}$       | s$^{-1}$ | *(Anderson, 1976)* Snow settling rate coefficient |
| `snow_settling_density_threshold` | 150           | kg m$^{-3}$ | *(Anderson, 1976)* Snow settling density threshold | 
| `base_snow_viscosity` | 3.7 x10$^{7}$             | Pa s | *(Anderson, 1976)* Base snow viscosity |
| `snow_viscosity_temperature_coeff` | 0.081        | K$^{-1}$ | *(Anderson, 1976)* Snow viscosity temperature coefficient |
| `snow_viscosity_density_coeff` | 0.018            | m$^{3}$ kg$^{-1}$ | *(Anderson, 1976)* Snow viscosity density coefficient |
| `MO550_intercept_regression_coeff` | 1.042        | - | *(Ligtenberg et al., 2011)* MO intercept regression coefficient for densities < 550 kg m$^{-3}$ |
| `MO550_gradient_regression_coeff` | 0.0916        | - | *(Ligtenberg et al., 2011)* MO gradient regression coefficient for densities  < 550 kg m$^{-3}$ |
| `MO830_intercept_regression_coeff` | 1.734        | - | *(Ligtenberg et al., 2011)* MO intercept regression coefficient for densities > 550 kg m$^{-3}$ |
| `MO830_gradient_regression_coeff` | 0.2039        | - | *(Ligtenberg et al., 2011)* MO gradient regression coefficient for densities  > 550 kg m$^{-3}$ |
| `densification_transition_min` | 530              | kg m$^{-3}$ | (Hybrid) Densification minimum threshold for method transition |
| `densification_transition_max` | 570              | kg m$^{-3}$ | (Hybrid) Densification maximum threshold for method transition |

<hr style="height:2px; background-color:#8b8b8b; border:none;" />

## Subsurface Remeshing Options

The subsurface remeshing options allow the user to modify the resolution of the subsurface grid.

| Parameter | Value | Units | Description |
|:---|:---:|:---:|---|
| `minimum_snow_layer_height` | 0.0005            | m | Minimum layer height |
| `maximum_simulation_layer_height` | 0.10        | m | Maximum height of fine layers |
| `maximum_coarse_layer_height` | 0.3             | m | Maximum height of coarse layers |
| `coarse_layer_threshold` | 21.                  | m | Threshold depth at which fine near-surface layers are merged into coarser deep layers |

<hr style="height:2px; background-color:#8b8b8b; border:none;" />

## Initial Conditions

The initial condition parameters control how the subsurface grid is initialised at the start of the simulation.

| Parameter | Value | Units | Description |
|:---|:---:|:---:|---|
| `initial_snowheight` | 2.00                    | m | Initial snowheight |
| `initial_snow_layer_heights` | 0.10            | m | Initial thickness of snow layers |
| `initial_snow_grain_size` | 0.10               | mm | Initial snow grain size |
| `initial_ice_grain_size` | 5.0                 | mm | Initial ice grain size |
| `initial_glacier_height` | 50.0                | m | Initial glacier height (without snowlayers) |
| `initial_glacier_layer_heights` | 1.0          | m | Initial thickness of glacier ice layers |
| `initial_upper_snowpack_density` | 250.0       | kg m$^{-3}$  | Top density for initial snowpack |
| `initial_lower_snowpack_density` | 275.0       | kg m$^{-3}$  | Bottom density for initial snowpack |
| `initial_upper_temperature` | -3.0             | °C | Upper boundary condition for initial temperature profile |
| `initial_lower_temperature` | 0.0              | °C | Lower boundary condition for initial temperature profile |

!!! note
    For detailed subsurface investigations, it is strongly reccomended to precede the main simulation with a spin-up/initialisation phase; otherwise, the initial years of the simulation will be heavily influenced by these arbitrary initial conditions.

??? "***Ex. $($4$)$ – Findel Glacier: Customising Model Parameters & Parameterisations ***"

    <br>
    !!! example

        For this *Findel Glacier* example, it is sufficient for demonstration purposes to simply retain all the current parameter & parameterisation settings at their default values. However, consider that for running a real simulation with the objective of attaining verifiable results, it will often be very important to carefully consider your choices here. In most cases, parameters need to be appropriately set to local observational data, with the remainder suitably calibrated in order for the model to produce the best results.


<hr style="height:2px; background-color:#8b8b8b; border:none;" />
