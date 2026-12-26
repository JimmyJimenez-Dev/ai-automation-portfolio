# AC Runs but Doesn't Cool (Blows Warm Air)

*Author: Jimmy Jimenez Wininter — Residential HVAC technician. For informational use by trained technicians. Always follow the manufacturer's instructions and local codes.*

## Symptoms

* The indoor blower is running and air comes out of the vents, but the air is warm or room temperature.
* The house temperature keeps rising even though the system appears to be "on."
* The outdoor unit (condenser) may be silent, or the outdoor fan may run while the compressor stays off.

## Safety first

* Line voltage (208/230 V) is present at the outdoor unit. Turn off the disconnect and the breaker before touching any electrical component.
* Apply lockout/tagout (LOTO) before any electrical repair or adjustment.
* Verify zero voltage with a meter before touching anything (test before touch).
* Capacitors store a charge even with the power off. Discharge them safely before handling (see *Capacitor Diagnosis and Replacement*).
* Refrigerant work requires EPA Section 608 certification.

## Tools needed

* Multimeter with capacitance (µF) function
* Insulated screwdrivers and nut drivers
* Lockout/tagout kit
* Thermometer (to measure supply and return air temperature)
* PPE: insulated gloves, safety glasses, closed work boots

## Step-by-step diagnosis

1. **Check the thermostat mode.** It must be set to **COOL**. If it is set to FAN, OFF, or HEAT, the blower can run but the system will not cool. A fan set to **ON** instead of **AUTO** also blows air continuously, even when the system is not cooling.
2. **Check the setpoint.** The setpoint must be below the room temperature. Example: if the room is 75°F and the thermostat is set to 80°F, the system will not call for cooling. Set it a few degrees below room temperature.
3. **Go to the outdoor unit and check if it is running.**

   * **Outdoor unit completely off (fan and compressor):** check for 24 V at the contactor coil. If there is no 24 V, check the transformer and low-voltage wiring (see *Outdoor Unit (Condenser) Not Running* and *Thermostat and Low-Voltage (24 V) Issues*).
   * **Outdoor fan runs but the compressor is off:** the most common cause is a failed **capacitor** (the compressor side of the dual run capacitor). Check it (see *Capacitor Diagnosis and Replacement* and *Compressor Won't Start / Hums*).
   * **Both fan and compressor are running:** the problem may be airflow or refrigerant. Check filters, the evaporator coil, and the condenser coil, then check refrigerant pressures (see *Airflow Problems* and *Frozen Evaporator Coil*).
4. **Measure the temperature split.** Measure the return air and supply air temperatures. A healthy system usually has a difference of roughly 16–22°F. A much smaller difference confirms the system is not cooling properly.

## Common causes & fixes

|Cause|Fix|
|-|-|
|Thermostat in FAN/OFF/HEAT mode|Set mode to COOL and fan to AUTO|
|Setpoint above room temperature|Set the temperature below room temperature|
|Failed compressor capacitor|Replace with a capacitor of the same µF rating|
|No 24 V at the outdoor unit|Diagnose the transformer, thermostat wiring, or safety switches|
|Tripped breaker or open disconnect|Reset/close and find out why it tripped|
|Dirty filters or coils|Clean or replace|
|Low refrigerant (leak)|Leak search and repair by an EPA-certified technician|

## Typical values / readings

* Temperature split (return minus supply): about 16–22°F
* Low-voltage control circuit: about 24–28 VAC
* Outdoor unit line voltage: 208/230 VAC (check the unit's nameplate)

## Pro tips from the field

* In most "blowing warm air" calls, the compressor is not running. Go to the outdoor unit early.
* Always check the thermostat first. It takes one minute, and sometimes it is the whole problem.
* If the outdoor fan runs but the compressor doesn't, think capacitor first.

## When to escalate

* The compressor still doesn't start with a good capacitor and correct voltage.
* You suspect a refrigerant leak and you are not EPA 608 certified.
* You see burned wires, melted terminals, or signs of electrical arcing.

