# Outdoor Unit (Condenser) Not Running

*Author: Jimmy Jimenez Wininter — Residential HVAC technician. For informational use by trained technicians. Always follow the manufacturer's instructions and local codes.*

## Symptoms
- The indoor blower runs, but the outdoor unit is completely silent: no fan, no compressor.
- The house does not cool.

## Safety first
- The outdoor unit has 208/230 V line voltage. Turn off the breaker and disconnect before working on it.
- Use lockout/tagout (LOTO) before any repair.
- Some voltage checks must be done with the power on. Only qualified technicians should do live measurements, with proper PPE and insulated tools.
- Verify zero voltage with a meter before touching components.

## Tools needed
- Multimeter
- Insulated screwdrivers
- Lockout/tagout kit
- PPE: insulated gloves, safety glasses, work boots

## Step-by-step diagnosis
1. **Check the thermostat.** It must be in COOL mode, with the setpoint below room temperature (see *AC Runs but Doesn't Cool*).
2. **Check the power supply.** Check the breaker in the electrical panel and the outdoor disconnect. Measure line voltage at the disconnect (208/230 V).
3. **Check for 24 V at the outdoor unit.** With the thermostat calling for cooling, measure the voltage across the contactor coil terminals.
   - **24 V present but the contactor doesn't pull in:** the contactor coil may be bad. Replace the contactor.
   - **Contactor pulled in but the unit doesn't run:** check voltage on the load side of the contactor, pitted contacts, and the capacitor.
   - **No 24 V at the contactor:** continue to step 4.
4. **Trace the low-voltage circuit.**
   - Check the transformer output at the indoor unit (R to C): it should be about 24–28 VAC.
   - Check that the thermostat is sending the cooling signal (Y wire).
   - Check the low-voltage wiring for broken, loose, or chewed wires.
   - Check safety switches in series with the Y signal, such as the condensate float switch or pressure switches. If one is open, the outdoor unit will not receive 24 V (see *Water Leaks / Clogged Condensate Drain*).
   - Check the fuse on the indoor control board (often 3 or 5 A).

## Common causes & fixes
| Cause | Fix |
|---|---|
| Thermostat not calling for cooling | Correct mode and setpoint |
| Tripped breaker / open disconnect | Reset and investigate the cause of the trip |
| Bad transformer (no 24 V output) | Replace the transformer |
| Blown control board fuse | Find the short in the low-voltage wiring, then replace the fuse |
| Open float switch (drain clogged) | Clear the condensate drain |
| Bad contactor coil or burned contacts | Replace the contactor |
| Broken low-voltage wire | Repair or replace the wire |

## Typical values / readings
- Transformer secondary (R to C): about 24–28 VAC
- Contactor coil with a cooling call: about 24 VAC
- Line voltage at disconnect: 208/230 VAC (check the nameplate)

## Pro tips from the field
- Start with the simple things: thermostat, breaker, disconnect.
- If the control board fuse is blown, don't just replace it. A shorted low-voltage wire will blow the new one too.
- A full condensate pan with a float switch is a common hidden reason why the outdoor unit gets no 24 V.

## When to escalate
- The breaker trips again immediately after reset (possible short or compressor fault).
- You find burned wiring or melted terminals.
- You are not trained or equipped to take live voltage measurements.
