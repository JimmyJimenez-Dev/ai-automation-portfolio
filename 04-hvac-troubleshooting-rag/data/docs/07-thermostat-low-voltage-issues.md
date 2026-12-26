# Thermostat and Low-Voltage (24 V) Issues

*Author: Jimmy Jimenez Wininter — Residential HVAC technician. For informational use by trained technicians. Always follow the manufacturer's instructions and local codes.*

## Symptoms
- The thermostat screen is blank, or the system doesn't respond to the thermostat.
- The indoor blower or the outdoor unit doesn't turn on when the thermostat calls for cooling.
- The system works intermittently.

## Safety first
- The transformer primary (120 V or 240 V) is line voltage. Turn off power before working on it, and apply lockout/tagout (LOTO) for repairs.
- Live 24 V measurements are lower risk, but the indoor unit and outdoor unit also contain line voltage nearby. Only trained technicians should measure live circuits.
- Turn off power before disconnecting or connecting thermostat wires, to avoid shorting the transformer or blowing the control board fuse.

## Tools needed
- Multimeter
- Insulated screwdrivers
- Wire stripper
- Jumper wire with insulated clips (for testing)
- PPE: insulated gloves, safety glasses

## Step-by-step diagnosis
1. **Check the thermostat settings.** Mode COOL, setpoint below room temperature, fan AUTO. If it uses batteries, replace them.
2. **Check the transformer.** At the indoor unit, measure R to C. It should read about 24–28 VAC.
   - **No voltage:** check the line voltage to the transformer primary and the control board fuse. If the primary has voltage but the secondary doesn't, replace the transformer.
3. **Check the signals at the indoor unit.** With a cooling call, measure:
   - **G to C** (blower signal): about 24 V. This signal reaches the blower relay or control board.
   - **Y to C** (cooling signal): about 24 V.
4. **Check 24 V at the outdoor contactor.** Measure across the contactor coil. With a cooling call, it should read about 24 V. If it's at the indoor unit but not outside, look for a broken wire or an open safety switch (such as a condensate float switch) in between.
5. **Test the thermostat** (trained technicians). At the indoor board, with power on, briefly jump R to Y and R to G. If the system starts, the problem is the thermostat or its wiring.

## Common causes & fixes
| Cause | Fix |
|---|---|
| Dead thermostat batteries | Replace batteries |
| Wrong thermostat settings | Set COOL, correct setpoint, fan AUTO |
| Failed transformer | Replace the transformer |
| Blown control board fuse | Find and fix the short, then replace the fuse |
| Loose, broken, or chewed wires | Repair the wiring |
| Open float switch or safety switch | Fix the underlying problem (for example a clogged drain) |
| Failed thermostat | Replace the thermostat |

## Typical values / readings
- R to C (transformer secondary): about 24–28 VAC
- G to C and Y to C with a call: about 24 VAC
- Contactor coil with a cooling call: about 24 VAC
- Common wire colors (may vary): R = red (24 V power), C = blue or black (common), Y = yellow (cooling), G = green (fan), W = white (heat)

## Pro tips from the field
- Wire colors are a convention, not a rule. Always follow the terminals, not the colors.
- A blown fuse almost always means a short somewhere. Look at outdoor low-voltage wires, which are often damaged by string trimmers or animals.
- Take a photo of the thermostat wiring before removing it.

## When to escalate
- The transformer or fuse keeps failing after replacement.
- The control board is damaged (burned traces or components).
- The wiring is damaged inside walls and needs to be replaced.
