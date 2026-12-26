# Compressor Won't Start / Hums

*Author: Jimmy Jimenez Wininter — Residential HVAC technician. For informational use by trained technicians. Always follow the manufacturer's instructions and local codes.*

## Symptoms
- The outdoor fan runs, but the compressor stays off.
- The compressor hums but does not start, or starts and shuts off after a few seconds.
- The house does not cool, and the refrigerant lines don't get cold.

## Safety first
- Turn off power and apply lockout/tagout (LOTO) before touching any component.
- Capacitors store a charge even with the power off. Discharge them safely before handling.
- A compressor that hums without starting draws high current and can overheat. Don't let it keep trying for long periods.
- Refrigerant work requires EPA Section 608 certification.

## Tools needed
- Multimeter with capacitance (µF) function
- Clamp meter (amps)
- Insulated screwdrivers
- Capacitor discharge tool (insulated, with resistor)
- Lockout/tagout kit
- PPE: insulated gloves, safety glasses, work boots

## Step-by-step diagnosis
1. **Confirm the basics.** The thermostat is calling for cooling and the outdoor unit has power and 24 V at the contactor (see *Outdoor Unit (Condenser) Not Running*).
2. **Check the capacitor.** If the fan runs but the compressor doesn't, the compressor side of the run capacitor (HERM terminal) is the most common cause. Test it (see *Capacitor Diagnosis and Replacement*).
3. **Check the contactor.** Look for pitted or burned contacts. Measure the voltage on both sides of the contactor while it is pulled in.
4. **Check if the compressor is overheated.** If the compressor shell is very hot, its internal thermal overload may be open. Let it cool down (this can take an hour or more) and test again.
5. **Check the compressor windings** (power off, wires disconnected). Measure resistance between C–S, C–R, and S–R. The largest reading should be S–R, which should equal C–S plus C–R. Also check for a short to ground (any terminal to the copper line or the shell).

## Common causes & fixes
| Cause | Fix |
|---|---|
| Failed run capacitor (HERM side) | Replace with the same µF rating |
| Pitted or burned contactor | Replace the contactor |
| Compressor overheated (open thermal overload) | Let it cool, then find the cause (low charge, dirty condenser coil) |
| Hard-starting compressor | A hard start kit may help (follow the manufacturer's guidance) |
| Open or grounded windings | Compressor replacement, by a qualified technician |

## Typical values / readings
- Capacitor: should read within the tolerance printed on its label (commonly ±5% or ±6% of rated µF)
- Windings: S–R is the highest resistance and equals C–S + C–R
- Control voltage at the contactor coil: about 24 VAC

## Pro tips from the field
- Fan running + compressor off = check the capacitor first. It is the most common fix.
- A humming compressor with a good capacitor may just be overheated. Give it time to cool before condemning it.
- Always find out *why* a part failed, not only replace it.

## When to escalate
- The windings are open or shorted to ground.
- The compressor still won't start with a good capacitor, a good contactor, and correct voltage.
- Compressor replacement involves refrigerant recovery and brazing: EPA 608 certification is required.
