---
og_title: FRICOSIPY | The Multi-layer Subsurface Model
og_description: Explanation of the processes and parameterisations governing the evolution of subsurface variables
---

# Multi-layer Subsurface Model

In the *FRICOSIPY* model, the subsurface is discretised according to an *Lagrangian* re-meshing algorithm: layers can translate vertically along the depth axis $(z)$ following mass exchange at the surface. Subsurface layers are regulated by a user-defined, fixed height threshold $(h_{\text{max}})$, upon exceeding which a new surface layer is created for further accumulation and all existing layers are shifted downwards.

Subsurface layers are defined according to their volumetric fraction of ice $(\phi_{\text{ ice}})$, water $(\phi_{\text{ water}})$, and air  $(\phi_{\text{ air}})$, with most of their inherent physical properties being derived from this volumetric composition.

![FRICOSIPY Multi-layer Subsurface Model](images/FRICOSIPY-subsurface-model.png)

<center><small> **Figure 6**: FRICOSIPY Multi-layer Subsurface Model </small></center>

<hr style="height:2px; background-color:#8b8b8b; border:none;" />

## <span style="display: inline-block; width: 1em; height: 1em;background-color: #BFBFBF; border: 2px solid #404040; border-radius: 4px; "></span>  Precipitation

![Alt text](icons/Meteo.png){width="125px" align=left}

<br style="clear: both;" />

Using the standard method, the input precipitation data $(P_{\text{ ref}})$ from the meteorological input file is adjusted to each spatial node $(x,y)$ according to a linear, elevation-dependant precipitation lapse rate $(\Gamma_{\text{ lapse}})$ and a precipitation multiplier $(M)$.

<div style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">
$$
P (x,y) = P_{\text{ ref}} \: \left[\: 1 + (Z (x,y) - Z_{\text{ ref}}) \: \Gamma_{\text{ lapse}} \: \right] \: M
$$
</div>
<small>where $P_{\text{ ref}}$ and $Z_{\text{ ref}}$ are the reference precipitation data and altitude of the input meteorological dataset, $Z (x,y)$ is the elevation of the spatial node, $\Gamma_{\text{ lapse}}$ is the linear precipitation lapse rate and $M$ is the precipitation multiplier. </small>

The *FRICOSIPY* model then uses a linear logistic transfer function based on the nodal air temperature to differentiate between solid and liquid precipitation. The proportion of snowfall scales between 100 % at 0 °C and 0 % at 2 °C [(Hantel et al., 2000)](https://doi.org/10.1002/(SICI)1097-0088(200005)20:6<615::AID-JOC489>3.0.CO;2-0). Snow is accumulated into the uppermost subsurface layer; rain is directly routed as liquid into the [percolation scheme](https://fricosipy.readthedocs.io/en/latest/subsurface_model/#percolation-refreezing).

<hr style="height:1px; background-color:#8b8b8b; border:none;" />

### Advanced Precipitation Methods

??? "**$(i)$ Mattea et al. (2021)**"

    <br>
    Alternatively, the user can employ the *three-phase anomaly* method of [Mattea et al. (2021)](https://doi.org/10.5194/tc-15-3181-2021) in which the model temporally downscales a spatially variable annual precipitation climatology into an hourly precipitation time series with adjustments for annual variability.

    <div style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">
    $$
    P (x,y) = C (x,y) \: A(i) \: D (t)
    $$
    </div>
    <small>where $C$ is the annual precipitation climatology (mm yr$^{-1}$) for a given spatial node $(x,y)$, $A$ is the normalised annual anamoly for a given year $(i)$ and $D$ is the temporal downscaling coefficient for a given timestep (t).</small>

    In order to use this method, the following variables must be provided in the input static and meteorological files:

    * **PRECIPITATION_CLIMATOLOGY** – Precipitation climatology [mm yr$^{-1}$] *(input static file)*
    * **PRECIPITATION_ANOMALY** – Precipitation anomaly [-] *(input meteorologicial file)*
    * **D** – Precipitation downscaling coefficient [-] *(input meteorologicial file)*

    !!! note
        The precipitation anomaly $(A)$ should be expressed as a normalised scaling factor (mean = 1) and the hourly precipitation data should be divided by its annual sum (for each respective year) for the downscaling coefficient $(D)$.

    !!! example 
        If a person intends to model the *Great Aletsch* glacier, all meteorological data is available from the [*Jungfraujoch*](https://www.meteosuisse.admin.ch/services-et-publications/applications/valeurs-mesurees-et-reseaux-de-mesure.html#param=messnetz-automatisch&station=JUN&table=false) station (*Meteo Swiss*), with the exception of precipitation. The user could therefore use the *three-phase anomaly* method with the following 
    
        * **Precipitation climatology** $(C)$ $\rightarrow$ [Precipitation 1991-2020 climate normals spatial map](https://www.meteoswiss.admin.ch/climate/the-climate-of-switzerland/climate-normals.html)
        * **Annual anomaly** $(A)$ $\rightarrow$ [*Monchsgrat* annual precipitation measurements](https://www.meteosuisse.admin.ch/services-et-publications/applications/valeurs-mesurees-et-reseaux-de-mesure.html#param=messnetz-manuell&station=MGR&table=false)
        * **Downscaling coefficient** $(D)$ $\rightarrow$ [*Grindelwald* hourly precipitation data](https://www.meteosuisse.admin.ch/services-et-publications/applications/valeurs-mesurees-et-reseaux-de-mesure.html#param=messnetz-manuell&station=GWA&table=false)

<hr style="height:1px; background-color:#8b8b8b; border:none;" />

### Fresh Snow Density Parameterisations

By default, the density of fresh snow layers $(\rho_{\text{ fresh snow}})$ is defined by the `fresh_snow_density` parameter. However, the user can also select a more advanced parameterisation to determine a value based on the concurrent meteorological conditions:

??? "**$(i)$ Vionnet et al. (2012) [Crocus]**"

    <br>
    Using the parameterisation of [Vionnet et al. (2012)](https://doi.org/10.5194/gmd-5-773-2012) as used in the *Crocus* model, the density of fresh snow $(\rho_{\text{ fresh snow}})$ is emperically-derived based on air temperature $(T_a)$ and wind speed $(V)$:
    
    <div style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">
    $$
    \rho_{\text{ fresh snow}} = \text{max} \left[ \: 109.0 + 6.0 \: T_a + 26.0 \: V^2 , \rho_{\text{ min}} \: \right]
    $$
    </div>
    <small>where $\rho_{\text{ min}} = 80$ kg m$^{-3}$ is the minimum fresh snow density (default value). </small>

---

??? "**$(ii)$ Schmucki et al. (2014) [SNOWPACK]**"

    <br>
    Using the parameterisation of [Schmucki et al. (2014)](https://doi.org/10.1016/j.coldregions.2013.12.004) as used in the *SNOWPACK* model, the density of fresh snow $(\rho_{\text{ fresh snow}})$ is emperically-derived based on air temperature $(T_a)$, relative humidity $(RH)$ and wind speed $(V)$:

    <div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; overflow-x:auto;">

    $$
    \rho_{\text{ fresh snow}} = 
    \begin{cases} 
    \text{max} \left[ \: 3.28 + 0.03 \: T_a - 0.36 - 0.75 \: \text{arcsin}(\sqrt{RH}) + 0.3 \; \log_{10}(V), \rho_{\text{ min}} \: \right], & T_a \geq -14^\circ \text{C} \\ 
    \text{max} \left[ \: 3.28 + 0.03 \: T_a - 0.75 \: \text{arcsin}(\sqrt{RH}) + 0.3 \; \log_{10}(V) , \rho_{\text{ min}} \: \right], & T_a < -14^\circ \text{C} 
    \end{cases}
    $$

    </div>
    <small>where $\rho_{\text{ min}} = 80$ kg m$^{-3}$ is the minimum fresh snow density (default value). </small>

---

!!! note

    The advanced [Vionnet et al. (2012)](https://doi.org/10.5194/gmd-5-773-2012) and [Schmucki et al. (2014)](https://doi.org/10.1016/j.coldregions.2013.12.004) fresh snow density parameterisations can produce extremely low density fresh snow layers during cold conditions with low wind speeds. While physically accurate, these can cause stability issues in the *FRICOSIPY* model, therefore the user is reccommended to adjust the `minimum_fresh_snow_density` parameter if these problems are encountered.

<hr style="height:2px; background-color:#8b8b8b; border:none;" />

## <span style="display: inline-block; width: 1em; height: 1em;background-color: #BFBFBF; border: 2px solid #404040; border-radius: 4px; "></span>  Percolation & Refreezing

![Alt text](icons/Percolation.png){width="125px" align=left}

<br style="clear: both;" />

The *FRICOSIPY* model employs a standard *bucket approach* percolation scheme whereby liquid water filters down into subsequent layers upon exceeding the layer saturation capacity – their irreducible water content $(\phi_{\text{ irr}})$. <br>

Penetrating shortwave radiation can also directly melt the ice matrix of subsurface layers, if they are warmed to the melting temperature, supplementing their water content. Subsurface water can also refreeze if there is sufficient cold content and volumetric capacity in layers – the latter being limited by the pore closure density $(\rho_{\text{ pore closure}})$ at the transition from firn to glacial ice.

<hr style="height:1px; background-color:#8b8b8b; border:none;" />

### Advanced Percolation Methods

??? "**$(i)$ *Darcy* (Hirashima et al., 2010)**"

    <br>
    The parameterisation of [Hirashima et al. (2010)](https://doi.org/10.3189/1998AoG26-1-64-68) simulates the percolation of water through the snowpack based on the *Darcy-Buckingham* law for fluid flow through an unsaturated porous medium:

    <div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">
      
    $$
    q = K \left( \frac{dh}{dz} + 1 \right)
    $$
    
    </div>    
    <small>where $q$ is the water flux (m s$^{-1}$), $K$ is the hydraulic conductivity (m s$^{-1}$) and $\frac{dh}{dz}$ is the hydraulic suction gradient. </small>
    
    The [van Genuchten (1980)](https://doi.org/10.2136/sssaj1980.03615995004400050002x) model is used to estimate the unsaturated hydraulic conductivity $(K)$ and hydraulic suction head $(h)$ based on a water retention curve for snow:
    
    <div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">
    
    $$
    K = K_\text{ sat} \: \Theta^{\frac{1}{2}} \: \left[\: 1 - \left( 1 - \Theta \right)^m \: \right]^2
    $$

    $$
    h = \frac{1}{\alpha} \: \left( \Theta^{-\frac{1}{m}} - 1 \right)^{\frac{1}{n}}
    $$

    $$
    m = 1 - 1/n
    $$

    $$
    n = 15.68 \: e^{(-0.46 \: d)} + 1
    $$

    $$
    \alpha = 7.3 \: d + e^{1.9}
    $$
      
    $$
    \Theta = \frac{\theta_{\:w} - \theta_{\:\text{ irr}}}{\theta_{\:ws} - \theta_{\:\text{ irr}}}
    $$
    
    </div>
    <small>where $K_\text{ sat}$ is the saturated hydraulic conductivity (m s$^{-1}$), $\Theta$ is the effective water saturation, $d$ is the snow grain size (mm), $\alpha$ & $n$ are the moisture curve characteristic parameters, $\theta_{\:w}$ is the actual volumetric liquid water content, $\theta_{ws}$ is the saturated volumetric water content and $\theta_{\text{ irr}}$ is the irreducible water content. </small>
        
    Typically, the water flux between subsurface layers is then determined by explicitly solving the *Darcy-Buckingham* equation:
    
    <div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">
    
    $$
    \int_0^{\Delta t} \: q \: dt = K \left( \frac{dh}{dz} + 1 \right) \Delta t
    $$
    
    </div>
    <br>
    
    However, this explicit scheme quickly becomes numerically unstable for large integration timesteps $(\Delta t)$. Therefore, the water transport model of [Hirashima et al. (2010)](https://doi.org/10.3189/1998AoG26-1-64-68) instead uses a simplified scheme enabling larger timesteps and greater computational efficieny.

    <div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">
    
    $$
    \int_0^{\Delta t} \: q \: dt = q_{\text{ lim}} \left[ \: 1 - \text{exp} \left( - \frac{q_0}{q_\text{ lim}} \: \Delta t_{\text{stable}} \: \right) \right]
    $$
    
    </div>
    <small>where $q_0$ is the initial water flux and $q_\text{ lim}$ is the limit / maximum amount of water that can be transported in a single stable integration timestep. </small>
    
    The stable integration timestap $(\Delta t_{\text{stable}})$ is determined according to the *Courant-Friedrichs-Lewy* (CFL) stability condition:
    
    <div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">
      
    $$
    \Delta t_{\text{stable}} \le \frac{1}{2} \text{min} \left( \frac{\Delta z^2}{K \: \frac{dh}{d\theta}} \right)
    $$
    
    </div>
    <small>where $\Delta z$ is the layer height (m), $K$ is the hydraulic conductivity (m s$^{-1}$) and $\frac{dh}{d\theta}$ is the inverse moisture gradient (m). </small>

<hr style="height:1px; background-color:#8b8b8b; border:none;" />

### Preferential Percolation Parameterisations

By default, whether using the bucket scheme or *Darcy*-governed flow, percolation in the *FRICOSIPY* model adheres to a simple, uniform / homogeneous wetting front. However, in reality, preferential flow can occur where water rapidly penetrates deep into the snowpack in localised columns. This has the potential to advect heat energy to great depths following the latent energy release of refreezing.

??? "**$(i)$ Marchenko et al. (2017)**"

    <br>
    The statistical preferential percolation scheme of [Marchenko et al. (2017)](https://doi.org/10.3389/feart.2017.00016) initially distributes all surface water in accordance with a normal Probability Density Function (PDF) up to a pre-defined characteristic preferential percolation depth ($z_{\text{lim}}$):
      
    <div style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">
    
    $$
    \text{PDF}_{\text{normal}}(z,z_{\text{ lim}}) = 2 \left[ \frac{\text{exp}\left( -\frac{z^2}{2 \sigma^2} \right)}{\sigma  \sqrt{2 \pi}} \right]
    $$
    
    $$
    \sigma = z_{\text{ lim}}\: / \: 3
    $$
    </div>
    <small>where $\sigma$ is the standard deviation of the probability density function and $z_{\text{ lim}}$ represents the pre-defined characteristic preferential percolation depth (m). </small>

<hr style="height:1px; background-color:#8b8b8b; border:none;" />

### Irreducible Water Content Parameterisations

??? "**$(i)$ Coléou and Lesaffre (1998)**"

    <br>
    Using the parameterisation of [Coléou and Lesaffre (1998)](https://doi.org/10.3189/1998AoG26-1-64-68), the irreducible water content $(\theta_{\text{ irr}})$ is empirically-derived based on observational data.
    
    <div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; overflow-x:auto;">
    
    $$
    \theta_{\text{ irr}} = 
    \begin{cases}
    9.0264 + 0.0099 \: \frac{(1 \: - \: \phi_{\text{ ice}})}{\phi_{\text{ ice}}},& \phi_{\text{ ice}} \leq 0.23 \\
    0.08 - 0.1023 \: (\phi_{\text{ ice}}-0.03)                         ,& 0.23 > \phi_{\text{ ice}} \leq 0.812\\
    0                                                              ,& \phi_{\text{ ice}} > 0.812
    \end{cases}
    $$
    
    </div>
    <small>where $\theta_{\text{ ice}}$ is the volumetric ice fraction of a given subsurface layers. </small>

<hr style="height:1px; background-color:#8b8b8b; border:none;" />

### Saturated Hydraulic Conductivitiy Parameterisations

??? "**$(i)$ Shimizu (1970)**"

    <br>
    Using the parameterisation of [Shimizu (1970)](http://hdl.handle.net/2115/20234), the saturated hydraulic conductivity $(K_{\text{ sat}})$ is empirically derived based on laboratory experiments.
    <div style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">
    $$
    K_{\text{ sat}} = 7.7 \times 10^{-4} \: \left[ \: \frac{d^2 g}{\nu} \: \right] \exp \: (-7.8 \times 10^{-3} \: \: \rho)
    $$
    </div>
    <small>where $d$ is the snow grain size (mm), $g = 9.81$ m s$^{-2}$ is the gravitational acceleration, $\nu = 1.8 \times 10^{-6}$ m$^{-2}$ s$^{-1}$ is the kinematic viscosity of water at 0$^{\circ}$C and $\rho$ is the subsurface layer density (kg m$^{-3}$). </small>

---

??? "**$(ii)$ Calonne et al. (2012)**"

    <br>
    Using the parameterisation of  [Calonne et al. (2012)](https://doi.org/10.5194/tc-6-939-2012), the saturated hydraulic conductivity $(K_{\text{ sat}})$ is empirically-derived based on 3-dimensional image-based computations.
    <div style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">
    $$
    K_{\text{ sat}} = 3.0 \: \left[ \frac{d}{2000} \right]^2 \: \exp \: (-0.0130 \: \rho) \left( \frac{g}{\nu} \right)
    $$
    </div>
    <small>where $d$ is the snow grain size (mm), $g = 9.81$ m s$^{-2}$ is the gravitational acceleration, $\nu = 1.8 \times 10^{-6}$ m$^{-2}$ s$^{-1}$ is the kinematic viscosity of water at 0$^{\circ}$C and $\rho$ is the subsurface layer density (kg m$^{-3}$).</small>

---
!!! note

    The parameterisations for hydraulic conductivity $(K_{\text{ sat}})$ are only applicable for users using the Darcy [(Hirashima et al., 2010)](https://doi.org/10.1016/j.coldregions.2010.09.003) percolation scheme.

<hr style="height:2px; background-color:#8b8b8b; border:none;" />

## <span style="display: inline-block; width: 1em; height: 1em;background-color: #BFBFBF; border: 2px solid #404040; border-radius: 4px; "></span>  Thermal Diffusion

![Alt text](icons/Diffusion.png){width="125px" align=left}

<br style="clear: both;" />

Thermal diffusion, the process by which heat energy moves through the subsurface, is governed by the *Fourier* heat equation:

<div style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">
$$
\frac{\delta T}{\delta t} = K \: \frac{\delta^{2} T}{\delta z^{2}} = \frac{k}{\rho \: c_p} \: \frac{\delta^{2} T}{\delta z^{2}}
$$
</div>
<small>where $K$ is the thermal diffusivity (m$^2$ s$^{-1}$), $k$ is the thermal conductivity (W m$^{-1}$ K$^{-1}$), $\rho$ is the density (kg m$^{-3}$) and $c_p$ is the specific heat capacity under constant pressure (J kg$^{-1}$ K$^{-1}$).  </small>
  
In the *FRICOSIPY* model, the heat equation is numerically solved using an explicit, second-order central difference scheme, constrained between two boundary conditions; 
the derived surface temperature $(T_{s})$ from the resolution of the [surface energy balance](https://fricosipy.readthedocs.io/en/latest/surface_energy_balance/) (*Dirichlet*) and a basal / geomethermal heat flux (*Neumann*) set by the `basal_heat_flux` parameter.

<div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">

$$
T_i^{\text{ new}} = T_i + \Delta t_{\text{stable}} \left[ \frac{ \frac{K_{i+1/2}\:(T_{i+1} - T_i)}{\Delta z_{i+1/2}} - \frac{K_{i-1/2}\:(T_i - T_{i-1})}{\Delta z_{i-1/2}} }{ \Delta z_i } \right] \qquad (\text{intermediary nodes})
$$

$$
T_n^{\text{ new}} = T_n + \Delta t_{\text{stable}} \left[ \frac{ \frac{Q_{\text{basal}} K_n}{k_n} - \frac{K_{n-1/2} (T_n - T_{n-1})}{\Delta z_{n-1/2}} }{ \frac{1}{4} z_{n-1} + \frac{3}{4} z_n } \right] \qquad (\text{basal node})
$$

</div>

<small>where $i$ is a given subsurface layers, $i \pm 1/2$ represents the interface property between i and the adjacent subsurface layer, $n$ is the total number of subsurface layers, $Q_{\text{ basal}}$ is the basal / geothermal heat flux (W m$^{-2}$) and $\Delta t_{\text{stable}}$ is the stable integration timestep. </small>

The stable integration timestap $(\Delta t_{\text{stable}})$ is determined according to the *Von Neumann* stability condition:

<div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">
  
$$
\Delta t_{\text{stable}} \le \frac{1}{2} \min \left( \frac{\Delta z_{i+1/2}^2}{K_{i+1/2}} \right)
$$

</div>

<hr style="height:1px; background-color:#8b8b8b; border:none;" />

### Thermal Conductivitiy Parameterisations

??? "**$(i)$ Calonne et al. (2019)** (*Recommended*)"

    <br> 
    Using the parameterisation of [Calonne et al. (2019)](https://doi.org/10.1029/2019GL085228), thermal conductivity $(k)$ is empirically-derived based on 3-dimensional image-based computations.
    
    <div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">
    
    $$
    k(\rho,T) = (1-\vartheta) \frac{k_{i}(T) \: k_{\:a}(T)}{k_{\:i}^{\text{ ref}} k_{\:a}^{\text{ ref}}} k_{\text{ snow}}^{\text{ ref}}(\rho) + \vartheta \frac{k_{\:i}(T)}{k_{\:i}^{\text{ ref}}} k_{\text{ firn}}^{\text{ ref}}(\rho)
    $$

    $$
    \vartheta = 1 / \left[ 1 + \text{exp}(-2a \: (\rho - \rho_{\:\text{ transition}})) \right]
    $$
    
    $$
    k_{\text{ firn}}^{\text{ ref}} = 2.107 + 0.003618 \: (\rho - \rho_{i})
    $$
    
    $$
    k_{\text{ snow}}^{\text{ ref}} = 0.024 - 1.23\rho \times 10^{-4} + 2.5 \times 10^{-6}\rho^2
    $$
    
    </div>
    <small>where $k_{\:i}(T)$ and $k_{\:a}(T)$ are the ice and air thermal conductivity at the temperature T, $k_{\:i}^{\text{ ref}}$ = 2.107 and $k_{\:a}^{\text{ ref}}$ = 0.024 <br> W m$^{-1}$ K$^{-1}$ are the ice and air thermal conductivities at the reference temperature of -3 $^\circ$C, $a$ = 0.02 m$^{3}$ kg$^{-1}$ and $\rho_{\:\text{transition}}$ = 450 kg m $^{-3}$. </small>

---

??? "**$(ii)$ Sturm (1997)**"

    <br> 
    Using the parameterisation of [Sturm (1997)](https://doi.org/10.3189/S0022143000002781), thermal conductivity $(k)$ is empirically-derived based on observational data.
    
    <div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; overflow-x:auto;">
   
    $$
    k (\rho) = 0.138 - 1.01 \: \rho + 3.233 \: \rho^2
    $$

    </div>
    <small>where $\rho$ (kg m$^{-3}$) is the density of subsurface layers. </small>
    
---

??? "**$(iii)$ Bulk-volumetric**"

    <br> 
    The bulk-volumetric method is the default approach of the original *COSIPY* model. Thermal conductivity $(k)$ is calculated as a volumetrically-weighted sum of reference values for ice, water and air.
    
    <div style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">
    $$
    k (\phi) = k_{\:i} \: \phi_{\:i} + k_{\:w} \: \phi_{\:w} + k_{\:a} \: \phi_{\:a}
    $$
    </div>
    <small>where $k_{\:i}$ = 2.22, $k_{\:w}$ = 0.55 & $k_{\:a}$ = 0.024 W m$^{-1}$ are the reference thermal conductivities and $\phi_{\:i}$,$\phi_{\:w}$ & $\phi_{\:a}$ are the volumetric fractions of ice, water and air respectively. </small>
         
<hr style="height:1px; background-color:#8b8b8b; border:none;" />

### Specific Heat Capacity Parameterisations

??? "**$(i)$ Yen (1981)**"

    <br> 
    Using the parameterisation of [Yen (1981)](https://apps.dtic.mil/sti/citations/ADA103734), specific heat capacity $(c_p)$ is empirically-derived based on observational data.
    
    <div style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">
    $$
    c_p (T) = 152.2 + 7.122 \: T
    $$
    </div>
    <small>where $T$ is the subsurface layer temperature (K). </small>

---

??? "**$(ii)$ Bulk-volumetric**"

    <br> 
    The bulk-volumetric method is the default approach of the original *COSIPY* model. Specific heat capacity $(c_p)$ is calculated as a volumetrically-weighted sum of reference values for ice, water and air.
    
    <div style="border:1px solid #ccc; padding:10px; background:#f9f9f9; max-width:100%; overflow-x:auto;">
    $$
    c_p (\phi) = c_{\:p,i} \: \phi_{\:i} + c_{\:p,w} \: \phi_{\:w} + c_{\:p,a} \: \phi_{\:a}
    $$
    
    </div>
    <small>where $c_{\:p,i}$ = 2050, $c_{\:p,w}$ = 4217 & $c_{\:p,a}$ = 1004.67 J kg$^{-1}$ K$^{-1}$ are the reference specific heat capacities (for constant pressure) and $\phi_{\:i}$,$\phi_{\:w}$ & $\phi_{\:a}$ are the volumetric fractions of ice, water and air respectively. </small>
    
<hr style="height:2px; background-color:#8b8b8b; border:none;" />

## <span style="display: inline-block; width: 1em; height: 1em;background-color: #BFBFBF; border: 2px solid #404040; border-radius: 4px; "></span> Dry Densification

![Alt text](icons/Densification.png){width="125px" align=left}

<br style="clear: both;" />

Dry densification $(\frac{\delta \rho}{\delta t})$ is the process by which snow & firn transforms over time into glacial ice due to overburden pressure and thermal metamorphosis. This excludes the effects of subsurface liquid refreezing, which is already accounted for in the [refreezing module](https://fricosipy.readthedocs.io/en/latest/subsurface_model/#percolation-refreezing).

<hr style="height:1px; background-color:#8b8b8b; border:none;" />

### Snow & Firn Densification Parameterisations

??? "**$(i)$ Anderson (1976)** (*Seasonal snowpack*)"

    <br>
    The parameterisation of [Anderson (1976)](https://repository.library.noaa.gov/view/noaa/6392) is a semi-empirical method that calculates the rate of densification based on the overburden pressure of the snowpack and snow metamorphosis:
    
    <div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; overflow-x:auto;">
    
    $$
    \frac{d\rho}{dt} = \left[ \frac{M_s g}{\eta} + c_1 \exp \left[ - 0.042 \: (T_m - T) - 0.046 \max \: (0, \rho - \rho_0 \:) \right] \right] \: \rho
    $$

    $$
    \eta \: (z,t) = \eta_0 \:\: \text{exp} \left[ c_4 \: (T_m - T) + c_5 \: \rho \: \right]
    $$
    
    </div>
    <small>where $M_s$ is the overlying snow mass, $\eta$ is the snow viscosity (kg m$^{-1}$ s$^{-1}$), $T$ is the current layer temperature (K), $T_m = 273.16$ K is the melting point temperature, $\rho$ is the layer density (kg m$^{-3}$), $\rho_0$ = 150 kg m$^{-3}$ is the snow settling density threshold, $c_1 = 2.8 \times 10^{-6}$ s$^{-1}$ is the snow settling rate coefficient, $\eta_0 = 3.7 \times 10^7$kg m$^{-1}$ s$^{-1}$ is the base snow viscosity, $c_4 = 0.081$ K$^{-1}$ is the snow viscosity temperature coefficient and $c_5 = 0.018$ m$^3$ kg$^{-1}$ is the snow viscosity density coefficient.</small>

    Generally, the *Anderson* method is best suited for modelling seasonal alpine or mid-latitude snowpacks; it is less effective when used to model the densification of cold firn in polar regions.
    
---

??? "**$(ii)$ Ligtenberg et al. (2011)** (*Polar ice sheet / cold firn*)"

    <br>
    The parameterisation of [Ligtenberg et al. (2011)](https://doi.org/10.5194/tc-5-809-2011) is derived from the semi-empirical method of [Arthern et al. (2010)](https://doi.org/10.1029/2009JF001306), which models densification based on the processes of sintering and lattice-diffusion creep of consolidated ice.
    
    <div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; overflow-x:auto;">
    
    $$
    \frac{d\rho}{dt} = \dot{b} \: \: MO \: g \:(\rho - \rho_{\text{ ice}}) \: \text{exp} \left[-\frac{E_{\text{c}}}{RT} + \frac{E_{\text{g}}}{R\overline{T}} \right]
    $$
    </div>
    <small> where $\dot{b}$ is the accumulation rate (mm yr$^{-1}$), $\rho$ is the layer density (kg m$^{-3}$), $T$ is the current layer temperature (K), $\overline{T}$ is the average layer temperature of the preceding year (K), $R$ = 8.314 J      mol$^{-1}$ K$^{-1}$ is the universal gas constant and $E_{\text{c}}$ = 60 kJ mol$^{-1}$ and $E_{\text{g}}$ = 42.4 kJ mol$^{-1}$ are the activation energies associated with creep by lattice diffusion and grain growth respectively. </small>

    The enhancement of [Ligtenberg et al. (2011)](https://doi.org/10.5194/tc-5-809-2011) furthers this by adding a dimensionless tuning ratio <br> $(MO$ - modelled to observed densification rates$)$ based on 48 firn cores from the Antarctic Ice Sheet (AIS) that scales the dry-firn compaction rate as a logarithmic function of the mean annual accumulation rate $(\dot{b})$. The tuning ratio $(MO)$ is calculated via linear least squares regression with a pair of unique intercept and gradient coefficients for both low and high density firn.

    <div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; overflow-x:auto;">
    
    $$
    MO_{\text{AIS}} \: (\dot{b}, \rho) = 
    \begin{cases} 
    MO_{\text{550}} = 1.435 - 0.151 \: \ln(\dot{b}), & \rho \lt 550 \text{ kg m}^{-3} \\\\
    MO_{\text{830}} = 2.366 - 0.293 \: \ln(\dot{b}), & \rho \geq 550 \text{ kg m}^{-3} 
    \end{cases}
    $$
    </div>

    [Kuipers Munneke et al. (2015)](https://doi.org/10.5194/tc-5-809-2011) found these regression values needed to be recalibrated for the Greenland Ice Sheet (GrIS), therefore the *FRICOSIPY* model enables the user to calibrate them as modifiable parameters.

    <div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; overflow-x:auto;">
    
    $$
    MO_{\text{GrIS}} \: (\dot{b}, \rho) = 
    \begin{cases} 
    MO_{\text{550}} = 1.042 - 0.0916 \: \ln(\dot{b}), & \rho \lt 550 \text{ kg m}^{-3} \\\\
    MO_{\text{830}} = 1.734 - 0.2039 \: \ln(\dot{b}), & \rho \geq 550 \text{ kg m}^{-3} 
    \end{cases}
    $$
    </div>

    Generally, the *Ligtenberg* / *Arthern* method is best suited for modelling the densification of cold firn in polar regions (i.e. *Greenland* or *Antarctica*); it is conversely less effective when used to model seasonal alpine or mid-latitude snowpacks.

    !!! note
        The *FRICOSIPY* model determines the accumulation rate $(\dot{b})$ based on the mean annual mass balance for each spatial node. It is therefore reccomended to precede a simulation using the [Ligtenberg et al. (2011)](https://doi.org/10.5194/tc-5-809-2011) method with a spin-up to enable the simulation to converge on a representative accumulation value. 

---

??? "**$(iii)$ Hybrid** (*Alpine glacier*)"

    <br>
    The hybrid scheme aims to combine both of the afforementioned densification methods into a cohesive approach suitable for an Alpine glacier. Lower density 'snow' layers are densified according to the approach of [Anderson (1976)](https://repository.library.noaa.gov/view/noaa/6392) whilst higher density 'firn' layers are transformed using the [Ligtenberg et al. (2011)](https://doi.org/10.5194/tc-5-809-2011) method.
    
    <div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; overflow-x:auto;">
    
    $$
    \frac{d\rho}{dt} = 
    \begin{cases} 
    \displaystyle \left(\frac{d\rho}{dt} \right) \scriptstyle\text{ Anderson (1976)}, & \rho \lt \rho_{\text{ transition min}} \qquad (\text{snow}) \\\\
    \displaystyle \left(\frac{d\rho}{dt} \right) \scriptstyle\text{ Ligtenberg et al. (2011)}, & \rho \gt \rho_{\text{ transition max}} \qquad (\text{firn}) 
    \end{cases}
    $$
    </div>
    <small> where $\rho_{\text{ transition min}}$ = 530 kg m$^{-3}$ and $\rho_{\text{ transition max}}$ = 570 kg m$^{-3}$ are the minimum and maximum threshold densities used to differentiate between the two densificaiton schemes (default values).</small>

    In order to prevent a sharp density interface occuring between these two densification schemes, a weighted linear transition zone is used.

    <div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; overflow-x:auto;">
    
    $$
    \frac{d\rho}{dt} = (1 - w) \left(\frac{d\rho}{dt} \right) {\scriptstyle \text{ Anderson (1976)}} + w \: \left(\frac{d\rho}{dt} \right) \scriptstyle\text{ Ligtenberg et al. (2011)} 
    $$

    $$
    w =  \frac{\rho - \rho_{\text{ transition min}}}{\rho_{\text{ transition max}} - \rho_{\text{ transition min}}} 
    $$
    
    </div>    

<hr style="height:1px; background-color:#8b8b8b; border:none;" />

### Ice Densification Parameterisations

??? "**$(i)$ Wilkinson et al. (1988)**"

<hr style="height:2px; background-color:#8b8b8b; border:none;" />

## <span style="display: inline-block; width: 1em; height: 1em;background-color: #BFBFBF; border: 2px solid #404040; border-radius: 4px; "></span>  Snow Metamorphism

![Alt text](icons/Metamorphism.png){width="125px" align=left}

<br style="clear: both;" />

<hr style="height:1px; background-color:#8b8b8b; border:none;" />

### Snow Metamorphism Parameterisations

Snow metamorphosis $(\frac{\delta d}{\delta t})$ is the process by which snow crystals evolve over time, expressed in the *FRICOSIPY* model by the growth in diametric snow grain size.

??? "**$(i)$ Katsushima et al. (2009)**"

    <br> 
    Using the parameterisation of [Katsushima et al. (2009)](https://doi.org/10.1016/j.coldregions.2009.09.002), snow grain size $(d)$ growth is determined using the emperical formulations of either [Brun (1989)](https://doi.org/10.3189/S0260305500007576) or [Tusima (1978)](https://doi.org/10.5331/seppyo.40.155); the latter being used when the gravimetric water content is above 10%.
        
    <div markdown="1" style="border:1px solid #ccc; padding:10px; background:#f9f9f9; overflow-x:auto;">

    $$
    \frac{\delta d}{\delta t} = 
    \begin{cases} 
    \frac{2}{\pi \: d^2} \: \left[ 1.28 \times 10^{-8} + \left( 4.22 \times 10^{-10} \: w^{3} \right) \right], & w \leq 10 \: \% \\ 
    \frac{2.5 \times 10^{-4}}{d^2} \: \frac{1}{3600}, & w > 10 \: \% 
    \end{cases}
    $$

    $$
    w = \left[ \frac{\phi_{\:w} \: \rho_{\:w}}{\rho} \right]
    $$

    </div>

    <small>where $d$ is the snow grain size (mm), $\phi_{\:w}$ is the volumetric liquid water content, $w$ is the gravimetric water content and $\rho_{\:w} = 1000$ kg m$^{-3}$ is the density of water.</small>    

<hr style="height:2px; background-color:#8b8b8b; border:none;" />
